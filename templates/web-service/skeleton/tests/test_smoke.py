def test_app_imports():
    from {{project_slug}}.main import app

    assert app.title
