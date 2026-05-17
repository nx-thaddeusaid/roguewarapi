from setuptools import setup

setup(
    name='roguewarapi',
    version='0.0.3',
    packages=['roguewarapi', 'roguewarapi.data'],
    url='',
    license='GPLv3',
    author='wmtorode',
    author_email='',
    description='Client API for RogueWar Site',
    extras_require={
        'test': ['pytest', 'pytest-benchmark', 'pytest-cov'],
    },
)
