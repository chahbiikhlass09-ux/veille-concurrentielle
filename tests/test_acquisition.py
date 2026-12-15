import pytest
from unittest.mock import patch, Mock
from src.acquisition.collector import collect
from src.acquisition.crawler import extract_urls
from src.acquisition.scraper import scrape
from src.acquisition.api_connector import fetch_from_api
from src.acquisition.resources import resource_to_raw_document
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

@patch('src.acquisition.crawler.time.sleep')
@patch('src.acquisition.crawler.RobotFileParser')
@patch('src.acquisition.crawler.requests.get')
def test_extract_urls_success(mock_get, mock_rp_class, mock_sleep):
    mock_rp = Mock()
    mock_rp.can_fetch.return_value = True
    mock_rp_class.return_value = mock_rp

    mock_response = Mock()
    mock_response.text = '<html><body><a href="/page1">Link 1</a><a href="https://other.com">External</a></body></html>'
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response
    
    urls = extract_urls("https://example.com", max_urls=10)
    
    assert "https://example.com/page1" in urls
    assert "https://other.com" not in urls
    mock_sleep.assert_called_once()

@patch('src.acquisition.crawler.time.sleep')
@patch('src.acquisition.crawler.RobotFileParser')
@patch('src.acquisition.crawler.requests.get')
def test_extract_urls_network_error(mock_get, mock_rp_class, mock_sleep):
    mock_rp = Mock()
    mock_rp.can_fetch.return_value = True
    mock_rp_class.return_value = mock_rp

    mock_get.side_effect = Exception("Network Error")
    urls = extract_urls("https://example.com")
    assert urls == []

@patch('src.acquisition.scraper.requests.get')
def test_scrape_success(mock_get):
    mock_response = Mock()
    mock_response.text = '<html><head><title>Test Page</title></head><body><p>Hello world</p></body></html>'
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response
    
    doc = scrape("https://example.com/page1", source_name="test_source")
    
    assert doc is not None
    assert doc.title == "Test Page"
    assert "Hello world" in doc.content
    assert doc.url == "https://example.com/page1"

@patch('src.acquisition.scraper.requests.get')
def test_scrape_network_error(mock_get):
    mock_get.side_effect = Exception("Network Error")
    doc = scrape("https://example.com/page1")
    assert doc is None

@patch('src.acquisition.api_connector.requests.get')
def test_fetch_from_api_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {
        'articles': [
            {'title': 'Titre 1', 'description': 'Contenu 1', 'url': 'http://test.com/1', 'publishedAt': '2023-01-01'},
            {'title': 'Titre 2', 'description': 'Contenu 2', 'url': 'http://test.com/2', 'publishedAt': '2023-01-02'}
        ]
    }
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    docs = fetch_from_api("https://api.example.com/news", source_name="test_api")

    assert len(docs) == 2
    assert docs[0].title == 'Titre 1'
    assert docs[0].source == 'test_api'

@patch('src.acquisition.api_connector.requests.get')
def test_fetch_from_api_network_error(mock_get):
    mock_get.side_effect = Exception("Network Error")
    docs = fetch_from_api("https://api.example.com/news")
    assert docs == []

@patch('src.acquisition.resources.requests.get')
def test_resource_csv(mock_get):
    mock_response = Mock()
    mock_response.text = "name,age\nAlice,30\nBob,25"
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response
    
    doc = resource_to_raw_document("https://example.com/data.csv", 'csv', 'test')
    assert doc is not None
    assert "Alice" in doc.content

@patch('src.acquisition.resources.requests.get')
def test_resource_image(mock_get):
    doc = resource_to_raw_document("https://example.com/logo.png", 'image', 'test')
    assert doc is not None
    assert "[Image]" in doc.content

@patch('src.acquisition.crawler.time.sleep')
@patch('src.acquisition.crawler.RobotFileParser')
@patch('src.acquisition.crawler.requests.get')
def test_extract_urls_blocked_by_robots(mock_get, mock_rp_class, mock_sleep):
    mock_rp = Mock()
    mock_rp.can_fetch.return_value = False
    mock_rp_class.return_value = mock_rp
    
    urls = extract_urls("https://example.com/secret")
    assert urls == []
    mock_get.assert_not_called()