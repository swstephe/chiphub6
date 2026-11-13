from api.camel import ApiRouter

router = ApiRouter(tags=["api"])


@router.get("/hello/", response=str)
def api_test(request):
    return "Hello World"
