import pytest

from antigendjango.settings import traces_sampler


def _context(user_agent="Mozilla/5.0", path="/api/antigens/", parent_sampled=None):
    return {
        "wsgi_environ": {"HTTP_USER_AGENT": user_agent, "PATH_INFO": path},
        "parent_sampled": parent_sampled,
    }


def test_kube_probe_on_api_root_is_dropped():
    context = _context(user_agent="kube-probe/1.29", path="/api/")

    assert traces_sampler(context) == 0


def test_kube_probe_on_other_path_is_sampled():
    context = _context(user_agent="kube-probe/1.29", path="/api/antigens/")

    assert traces_sampler(context) == 1.0


def test_browser_request_on_api_root_is_sampled():
    assert traces_sampler(_context(path="/api/")) == 1.0


def test_context_without_wsgi_environ_is_sampled():
    assert traces_sampler({"parent_sampled": None}) == 1.0


@pytest.mark.parametrize(("parent_sampled", "expected"), [(True, 1.0), (False, 0.0)])
def test_parent_sampling_decision_is_followed(parent_sampled, expected):
    context = _context(parent_sampled=parent_sampled)

    assert traces_sampler(context) == expected


def test_kube_probe_is_dropped_even_if_parent_sampled():
    context = _context(user_agent="kube-probe/1.29", path="/api/", parent_sampled=True)

    assert traces_sampler(context) == 0
