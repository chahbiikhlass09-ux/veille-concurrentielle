from src.acquisition.collector import collect
from src.common.models import Source

def test_collect_local_feed():
    assert len(collect(Source("s", "data/samples/feed.xml"))) == 2

def test_collect_unsupported_type():
    source = Source(name="test", url="http://test.com", type="api")
    assert collect(source) == []

def test_collect_invalid_url():
    source = Source(name="test", url="http://url-invalide-qui-nexiste-pas.com/rss", type="rss")
    result = collect(source)
    assert isinstance(result, list)