from api.ninja import Router

router = Router(tags=["api"])


@router.get("/hello/", response=str)
def api_test(request):
    return "Hello World"
