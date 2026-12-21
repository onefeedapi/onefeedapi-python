import json
import re

NAME = 'video-snapshots'
COLUMNS = 'platform video_id fetched_at views previous_views delta likes'.split()
PATHS = {'douyin': 'douyin/videos/metrics', 'tiktok': 'tiktok/videos/get',
         'youtube': 'youtube/videos/get', 'instagram': 'instagram/posts/get'}


def plan(c):
    jobs = {}
    for row in c['videos']:
        platform, key = row['platform'], row['id']
        pattern = {'youtube': '[A-Za-z0-9_-]{11}', 'instagram': '[A-Za-z0-9_-]{1,11}'}.get(platform, '[0-9]{1,24}')
        if not re.fullmatch(pattern, key):
            raise ValueError('Invalid video ID')
        previous = row.get('previous_views')
        if previous is not None and (type(previous) is not int or previous < 0):
            raise ValueError('Expected nonnegative integer baseline')
        jobs.setdefault((platform, key), (PATHS[platform], {'id': key}, '0.002'))
    return list(jobs.values())


def consume(job, response, state, config):
    platform = next(k for k, path in PATHS.items() if path == job[0])
    key = job[1]['id']
    previous = next(r.get('previous_views') for r in config['videos']
                    if r['platform'] == platform and r['id'] == key)
    item = response['data']['item']
    if str(item['id']) != key:
        raise ValueError('Unexpected video ID')
    metrics = item.get('metrics') or {}
    views = metrics.get('views')
    delta = views - previous if views is not None and previous is not None else None
    state['rows'][platform + ':' + key] = dict(platform=platform, video_id=key,
        fetched_at=response['meta']['fetched_at'], views=views, previous_views=previous,
        delta=delta, likes=metrics.get('likes'))
    return True


def files(folder, state, save):
    snapshot = [{'platform': r['platform'], 'id': r['video_id'], 'previous_views': r['views']}
                for r in state['rows'].values()]
    save(folder / 'next-input.json', json.dumps({'videos': snapshot}, indent=2) + '\n')
