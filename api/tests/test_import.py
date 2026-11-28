from helper import build_app  # noqa: F401  (경로/환경변수 세팅)


def test_import_modules():
    """주요 모듈들이 오류 없이 import 되는지 확인"""
    import dependencies  # noqa: F401
    import models  # noqa: F401
    import schemas  # noqa: F401
    import settings  # noqa: F401

    app = build_app()
    paths = {route.path for route in app.routes}
    assert "/items/" in paths
    assert "/search/" in paths
