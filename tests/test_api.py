from httpx import AsyncClient


# async def test_generate_slug(ac: AsyncClient):
#     result = await ac.post("/short_url", json={"long_url":"https://my-site.com"})
#     assert result.status_code == 200

async def test_create_and_redirect(ac: AsyncClient) -> None:
    create_resp = await ac.post(
        "/short_url",
        json={"long_url": "https://my-site.com"},
    )
    assert create_resp.status_code == 200

    slug = create_resp.json()["data"]
    assert isinstance(slug, str)
    assert len(slug) == 6

    redirect_resp = await ac.get(f"/{slug}", follow_redirects=False)
    assert redirect_resp.status_code == 302
    assert redirect_resp.headers["location"] == "https://my-site.com"


async def test_redirect_not_found(ac: AsyncClient) -> None:
    resp = await ac.get("/no_such", follow_redirects=False)

    assert resp.status_code == 404
    body = resp.json()
    assert body["error_code"] == "NoLongUrlFoundError"
