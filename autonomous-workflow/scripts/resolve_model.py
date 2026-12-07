#!/usr/bin/env python3
"""Resolve phase policy against a supplied, runtime-verified model catalog."""
import argparse
import copy
import json
from pathlib import Path

PHASES = ('research', 'consult', 'plan', 'implement', 'review', 'push')
DEFAULT = Path(__file__).resolve().parents[1] / 'config' / 'model-policy.json'
EFFORTS = {'none', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max', 'ultra'}


def merge(base, override):
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def pair(value):
    if not isinstance(value, dict) or set(value) != {'model', 'effort'}:
        raise ValueError('Model selection requires exactly model and effort')
    if not isinstance(value['model'], str) or not value['model'].strip() or value['effort'] not in EFFORTS:
        raise ValueError('Invalid model or reasoning effort')


def validate(policy):
    if set(policy) - {'version', 'mode', 'max_escalations', 'max_review_cycles', 'profiles', 'phases'}:
        raise ValueError('Unknown policy field')
    if policy['version'] != 1 or policy['mode'] not in ('fixed', 'auto', 'hybrid'):
        raise ValueError('Unsupported policy version or mode')
    for key in ('max_escalations', 'max_review_cycles'):
        if type(policy[key]) is not int or not 0 <= policy[key] <= 10:
            raise ValueError('Invalid retry limit: ' + key)
    if set(policy['phases']) != set(PHASES):
        raise ValueError('Policy must contain exactly the six phases')
    for candidates in policy['profiles'].values():
        if not isinstance(candidates, list) or not candidates:
            raise ValueError('Profiles need ordered model candidates')
        for candidate in candidates:
            pair(candidate)
    for name, phase in policy['phases'].items():
        if set(phase) - {'profile', 'complex_profile', 'escalated_profile', 'signals', 'fixed', 'fallbacks'}:
            raise ValueError('Unknown phase field: ' + name)
        for field in ('profile', 'complex_profile', 'escalated_profile'):
            if phase[field] not in policy['profiles']:
                raise ValueError('Unknown profile: ' + phase[field])
        if not isinstance(phase['signals'], list) or not all(isinstance(s, str) for s in phase['signals']):
            raise ValueError('Signals must be strings')
        if 'fixed' in phase:
            pair(phase['fixed'])
        if policy['mode'] == 'fixed' and 'fixed' not in phase:
            raise ValueError('Fixed mode requires every phase to be pinned')
        if not isinstance(phase.get('fallbacks', []), list):
            raise ValueError('Fallbacks must be a list')
        for candidate in phase.get('fallbacks', []):
            pair(candidate)


def load_policy(project=None, request=None):
    policy = json.loads(DEFAULT.read_text())
    for path in (project, request):
        if path:
            policy = merge(policy, json.loads(Path(path).read_text()))
    validate(policy)
    return policy


def catalog_map(catalog):
    """Accept app-server model/list data, not model self-reported identity."""
    return {row['model']: {e['reasoningEffort'] for e in row['supportedReasoningEfforts']}
            for row in catalog['data']}


def resolve(policy, phase, catalog, complexity='simple', signals=(), escalation=0, override=None):
    validate(policy)
    if phase not in PHASES or complexity not in ('simple', 'complex'):
        raise ValueError('Unknown phase or complexity')
    if type(escalation) is not int or not 0 <= escalation <= policy['max_escalations']:
        raise ValueError('Escalation limit exceeded')
    config = policy['phases'][phase]
    unknown = set(signals) - set(config['signals'])
    if unknown:
        raise ValueError('Unsupported escalation signals: ' + ', '.join(sorted(unknown)))
    pinned = override or (config.get('fixed') if policy['mode'] != 'auto' else None)
    profile = None
    if pinned:
        pair(pinned)
        if escalation:
            raise ValueError('Fixed model cannot be automatically escalated')
        # A one-request pin never inherits fallbacks for a different project pin.
        candidates = [pinned] + ([] if override else config.get('fallbacks', []))
        reason = 'explicit override' if override else 'fixed phase setting'
    else:
        key = 'escalated_profile' if signals or escalation else ('complex_profile' if complexity == 'complex' else 'profile')
        profile = config[key]
        candidates = policy['profiles'][profile]
        reason = ', '.join(signals) or ('reasoning escalation' if escalation else complexity + ' task')
    available = catalog_map(catalog)
    for index, candidate in enumerate(candidates):
        if candidate['effort'] in available.get(candidate['model'], set()):
            return dict(candidate, phase=phase, profile=profile, fixed=bool(pinned),
                        reason=reason, fallback=index > 0, escalation=escalation)
    raise ValueError('No allowed model/effort available for ' + phase)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=PHASES)
    parser.add_argument('--catalog', required=True, help='Runtime model/list response JSON')
    parser.add_argument('--project-policy')
    parser.add_argument('--request-policy')
    parser.add_argument('--complexity', choices=['simple', 'complex'], default='simple')
    parser.add_argument('--signal', action='append', default=[])
    parser.add_argument('--escalation', type=int, default=0)
    parser.add_argument('--model')
    parser.add_argument('--effort')
    args = parser.parse_args()
    try:
        if bool(args.model) != bool(args.effort):
            raise ValueError('--model and --effort must be specified together')
        result = resolve(load_policy(args.project_policy, args.request_policy), args.phase,
                         json.loads(Path(args.catalog).read_text()), args.complexity,
                         args.signal, args.escalation,
                         {'model': args.model, 'effort': args.effort} if args.model else None)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
