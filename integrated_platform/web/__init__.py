"""Web interface package.

The ``web`` package exposes a FastAPI application that wraps the
blockchain and smart contracts defined in the core modules.  It
provides RESTful endpoints for uploading files, managing bookings
and handling transport requests.  The API is documented via
OpenAPI and can be explored through the automatically generated
Swagger UI at ``/docs`` when the server is running.
"""