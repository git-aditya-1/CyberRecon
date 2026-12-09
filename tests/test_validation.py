import pytest
from cyberrecon.validation import TargetValidationError,validate_target

@pytest.mark.parametrize("url",["http://127.0.0.1:5055","https://localhost/demo","http://[::1]:8080/"])
def test_allows_loopback(url): assert validate_target(url).port>0
@pytest.mark.parametrize("url",["https://example.com","file:///etc/passwd","http://127.0.0.1:99999","http://user:pass@localhost","http://localhost/#secret","not-a-url"])
def test_rejects_out_of_scope(url):
    with pytest.raises(TargetValidationError): validate_target(url)
