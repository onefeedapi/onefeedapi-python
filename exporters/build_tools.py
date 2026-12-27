"""Build independent wheels with no runtime dependencies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

TOOLS = {
    'rednote-comments': ('xiaohongshu/notes/comments/list','0.09','RedNote (Xiaohongshu) comments to CSV','0123456789abcdef01234567','Compare buyer questions. Two identical comments from different IDs stay separate. Use a note ID or shared URL. The cap allows higher-priced compatible routes.','小红书一级评论按 ID 去重，保留不同用户的同文提问。可传笔记链接或 ID。'),
    'douyin-comments': ('douyin/videos/comments/list','0.002','Douyin video comments to CSV','1234567890123456789','Review purchase intent by video ID or link. Import IDs as text in spreadsheets. The number of rows sampled is not the total number of comments on a video.','按抖音视频 ID 或链接导出评论，表格请按文本导入长 ID。抽样行数不代表视频评论总数。'),
    'bilibili-comments': ('bilibili/videos/comments/list','0.002','Bilibili BV comments to CSV','BV1ECeJ65EZS','Use the BV number from the watch page. Order reflects the default ranking. For moderation review keep the publication time alongside the comment, since ranking can change between pages.','使用 B 站 BV 号。默认排序可能随时间变化，建议保留发布时间核对。'),
    'channels-transcript': ('wechat_channels/videos/transcript/get','0.18','WeChat Channels transcripts and timed segments','https://weixin.qq.com/sph/EXAMPLE','Submit a public link once. The cap covers the duration check and transcription. Processing jobs settle automatically even if you close the terminal. Resume promptly with the same arguments to retrieve transcript.txt and segments.json in seconds.','视频号公开链接只提交一次，预算包含时长查询与转写。关闭终端仍会自动结算。续取可导出全文和秒级时间段。'),
    'wechat-articles': ('wechat_mp/accounts/articles/list','0.02','WeChat Official Account article history and read counts','gh_example','Use the original account ID. By default only the article index is fetched. --reads 3 allows up to three additional lookups at $0.02 each for eligible long links. A lower_bound value means at least that many reads. A blank value is unknown.','传公众号原始 ID。默认只导出历史文章。--reads 3 最多另查三篇长链接的阅读数，每篇上限 $0.02。lower_bound 表示下限，空白不是零。')
}
ROOT = Path(__file__).resolve().parent


def build(slug, details):
    route, cap, title, example, note, zh = details
    name = 'onefeedapi-' + slug
    module = name.replace('-', '_')
    spec = ('py-'+slug,route,cap)
    args = '' if slug=='channels-transcript' else ' --pages 2'
    if slug=='wechat-articles':
        args += ' --reads 3'
    def link(path):
        return 'https://onefeedapi.com/'+path+'/?utm_source=pypi&utm_medium=referral&utm_campaign=py-'+slug
    docs = f"""# {title}

{note}

{zh}

~~~sh
python -m pip install {name}
{name} {example}{args}
~~~

This prints the USD ceiling offline. Replace the example, set ONEFEED_API_KEY privately and append --yes only after reviewing the cost. Failed calls are free. Successful empty pages can be billed. Each request has a hard ceiling of USD {cap}. Use only data you are authorized to process.

Use --out with a fresh directory. For an interrupted run repeat the command with --resume --yes using the same key and options. Do not run concurrent copies. Cursors can expire within an hour. Recovery stops at 23 hours. Keep private.json private, as it contains results and may contain temporary credentials. Never commit the run directory.

默认仅离线预览。设置环境变量 ONEFEED_API_KEY 后，确认预算才加 --yes。中断后用相同参数追加 --resume，勿并行运行。请保护本地结果及临时凭据。

[API guide]({link('apis/'+route)}) · [Pricing]({link('pricing')}) · [Get an API key]({link('en/console')})
"""
    if slug=='wechat-articles':
        docs += f" · [Read count fields]({link('apis/wechat_mp/articles/metrics')})"
    with TemporaryDirectory() as work:
        folder = Path(work)
        code = (ROOT/'runner.py').read_text() + f'\n\ndef main():\n    return launch({spec!r})\n'
        (folder/(module+'.py')).write_text(code)
        config = dict(name=name,version='0.1.0',description=title,author='OneFeedAPI',
                      long_description=docs,long_description_content_type='text/markdown',
                      py_modules=[module],python_requires='>=3.9',url=link('apis/'+route),
                      project_urls={'Source':'https://github.com/onefeedapi/onefeedapi-python/tree/main/exporters',
                                    'Pricing':link('pricing'),'Sign up':link('en/console')},
                      entry_points={'console_scripts':[name+'='+module+':main']})
        (folder/'setup.py').write_text('from setuptools import setup\nsetup(**'+repr(config)+')\n')
        subprocess.run([sys.executable,'setup.py','-q','bdist_wheel','-d',str(ROOT/'dist')],cwd=work,check=True)


if __name__=='__main__':
    for slug, details in TOOLS.items():
        build(slug,details)
