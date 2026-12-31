
class CorrelationMiddleware:
    def __init__(self, app):
        self.app = app
    
    def process_request(self, request):
        import uuid
        import time
        request.state.correlation_id = "{0}_{1}".format(uuid.uuid4().hex[:8], int(__import__("time").time()*1000))
        return self.app.process_request(request)
    
    def process_response(self, response):
        return response
