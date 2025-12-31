"""FastAPI application exposing the platform services.

To run the app:

    python -m integrated_platform.main serve

Once running, visit http://localhost:8001/docs to explore the API.
"""

from __future__ import annotations

from typing import List, Optional
import os

from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Body, Response, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from ..blockchain.blockchain import Blockchain
from ..blockchain.smart_contracts.file_sharing import FileSharingContract
from ..blockchain.smart_contracts.booking import BookingContract
from ..blockchain.smart_contracts.transport import TransportContract
from ..modules.auth.users import UserManager


# Pydantic models for request bodies
class BookingRequest(BaseModel):
    service: str
    user: str
    time_slot: str

class BookingAction(BaseModel):
    provider: Optional[str] = None
    user: Optional[str] = None

class GrantAccessRequest(BaseModel):
    user: str
    granter: str

class TransportRequest(BaseModel):
    origin: str
    destination: str
    user: str

class TransportAssignRequest(BaseModel):
    driver: str
    provider: str

class TransportCompleteRequest(BaseModel):
    provider: str

class RegisterRequest(BaseModel):
    username: str
    password: str
    full_name: str
    role: str

class LoginRequest(BaseModel):
    username: str
    password: str


def create_app() -> FastAPI:
    """Factory to create a FastAPI application."""
    app = FastAPI(title="Integrated Blockchain Platform API")

    # Setup templates and static files
    web_dir = os.path.dirname(__file__)
    templates = Jinja2Templates(directory=os.path.join(web_dir, "templates"))
    app.mount("/static", StaticFiles(directory=os.path.join(web_dir, "static")), name="static")

    # Instantiate blockchain and contracts.  In a real application
    # persistent storage and dependency injection would be used.
    blockchain = Blockchain(max_transactions_per_block=5)
    file_contract = FileSharingContract(blockchain)
    booking_contract = BookingContract(blockchain)
    transport_contract = TransportContract(blockchain)
    user_manager = UserManager()

    # Helper function to get current user
    def get_current_user(request: Request) -> Optional[dict]:
        """Get current user from session cookie."""
        session_token = request.cookies.get("session_token")
        if not session_token:
            return None
        return user_manager.get_user_from_session(session_token)

    # Authentication Pages
    @app.get("/login", response_class=HTMLResponse)
    def login_page(request: Request):
        """Login page."""
        # Redirect if already logged in
        user = get_current_user(request)
        if user:
            return RedirectResponse(url="/", status_code=302)
        return templates.TemplateResponse("login.html", {"request": request})

    @app.get("/register", response_class=HTMLResponse)
    def register_page(request: Request):
        """Registration page."""
        # Redirect if already logged in
        user = get_current_user(request)
        if user:
            return RedirectResponse(url="/", status_code=302)
        return templates.TemplateResponse("register.html", {"request": request})

    # HTML Pages
    @app.get("/", response_class=HTMLResponse)
    async def dashboard(request: Request):
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login", status_code=302)
        return templates.TemplateResponse("dashboard.html", {"request": request, "user": user})

    @app.get("/files", response_class=HTMLResponse)
    async def files_page(request: Request):
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login", status_code=302)
        return templates.TemplateResponse("files.html", {"request": request, "user": user})

    @app.get("/bookings", response_class=HTMLResponse)
    async def bookings_page(request: Request):
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login", status_code=302)
        return templates.TemplateResponse("bookings.html", {"request": request, "user": user})

    @app.get("/transport", response_class=HTMLResponse)
    async def transport_page(request: Request):
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login", status_code=302)
        return templates.TemplateResponse("transport.html", {"request": request, "user": user})

    @app.get("/blockchain", response_class=HTMLResponse)
    async def blockchain_page(request: Request):
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login", status_code=302)
        return templates.TemplateResponse("blockchain.html", {"request": request, "user": user})

    # API: Authentication operations
    @app.post("/auth/register")
    def register(req: RegisterRequest):
        """Register a new user."""
        success = user_manager.register(
            username=req.username,
            password=req.password,
            full_name=req.full_name,
            role=req.role
        )

        if not success:
            raise HTTPException(status_code=400, detail="Username already exists")

        return {"message": "Registration successful"}

    @app.post("/auth/login")
    def login(req: LoginRequest, response: Response):
        """Login and create session."""
        session_token = user_manager.authenticate(req.username, req.password)

        if not session_token:
            raise HTTPException(status_code=401, detail="Invalid username or password")

        # Set session cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            max_age=86400 * 7,  # 7 days
            samesite="lax"
        )

        user = user_manager.get_user_from_session(session_token)
        return {"message": "Login successful", "user": user}

    @app.post("/auth/logout")
    def logout(request: Request, response: Response):
        """Logout and destroy session."""
        session_token = request.cookies.get("session_token")
        if session_token:
            user_manager.logout(session_token)

        response.delete_cookie("session_token")
        return {"message": "Logout successful"}

    @app.get("/api/users")
    def list_users(request: Request):
        """List all users (for dropdowns, etc)."""
        user = get_current_user(request)
        if not user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        users = user_manager.list_users()
        # Filter out current user from the list
        users = [u for u in users if u["username"] != user["username"]]
        return {"users": users}

    @app.get("/auth/me")
    def get_current_user_info(request: Request):
        """Get current logged-in user info."""
        user = get_current_user(request)
        if not user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        return user

    # API: Blockchain operations
    @app.get("/api/blockchain")
    def get_blockchain_info():
        """Get blockchain statistics and information."""
        total_tx = sum(len(block.transactions) for block in blockchain.chain)

        # Count files and bookings
        file_count = len(file_contract.files)
        booking_count = len(booking_contract.reservations.bookings)

        # Get recent transactions
        recent_tx = []
        for block in reversed(blockchain.chain[-5:]):  # Last 5 blocks
            for tx in reversed(block.transactions):
                recent_tx.append({
                    'tx_id': tx.tx_id,
                    'type': tx.tx_type,
                    'sender': tx.sender,
                    'timestamp': tx.timestamp,
                    'payload': tx.payload
                })

        return {
            'total_blocks': len(blockchain.chain),
            'total_transactions': total_tx,
            'file_count': file_count,
            'booking_count': booking_count,
            'is_valid': blockchain.is_chain_valid(),
            'pending_transactions': len(blockchain.pending_transactions),
            'last_block_hash': blockchain.chain[-1].block_hash if blockchain.chain else None,
            'recent_transactions': recent_tx[:20]
        }

    @app.get("/api/blockchain/full")
    def get_full_blockchain():
        """Get the complete blockchain."""
        return {
            'chain': [
                {
                    'index': block.index,
                    'timestamp': block.timestamp,
                    'transactions': [
                        {
                            'tx_id': tx.tx_id,
                            'type': tx.tx_type,
                            'sender': tx.sender,
                            'timestamp': tx.timestamp,
                            'payload': tx.payload
                        }
                        for tx in block.transactions
                    ],
                    'previous_hash': block.previous_hash,
                    'block_hash': block.block_hash,
                    'nonce': block.nonce
                }
                for block in blockchain.chain
            ],
            'pending_transactions': [
                {
                    'tx_id': tx.tx_id,
                    'type': tx.tx_type,
                    'sender': tx.sender,
                    'timestamp': tx.timestamp,
                    'payload': tx.payload
                }
                for tx in blockchain.pending_transactions
            ]
        }

    # File operations
    @app.get("/api/files")
    def list_files():
        """List all uploaded files."""
        return {
            'files': [
                {
                    'file_id': file_id,
                    **metadata
                }
                for file_id, metadata in file_contract.files.items()
            ]
        }

    @app.post("/files/upload")
    async def upload_file(file: UploadFile = File(...), user: str = "", permitted_users: str = "[]"):
        # Save uploaded file to a temporary path
        contents = await file.read()
        # Use the original filename as a temporary path within /tmp
        import tempfile
        import json
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, file.filename)
        with open(temp_path, "wb") as f:
            f.write(contents)

        # Use default user if not provided
        owner = user if user else "anonymous"

        # Parse permitted_users from JSON string
        try:
            permitted_users_list = json.loads(permitted_users)
        except (json.JSONDecodeError, TypeError):
            permitted_users_list = []

        file_id = file_contract.upload_file(temp_path, owner=owner, permitted_users=permitted_users_list)
        return {"file_id": file_id}

    @app.get("/files/{file_id}")
    def get_file_metadata(file_id: str):
        meta = file_contract.files.get(file_id)
        if meta is None:
            raise HTTPException(status_code=404, detail="File not found")
        return meta

    @app.post("/files/{file_id}/grant")
    def grant_file_access(file_id: str, req: GrantAccessRequest):
        try:
            file_contract.grant_access(file_id, user=req.user, granter=req.granter)
        except (KeyError, PermissionError) as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"message": "Access granted"}

    # Booking operations
    @app.get("/api/bookings")
    def list_bookings():
        """List all bookings."""
        return {
            'bookings': [
                {
                    'booking_id': booking_id,
                    **details
                }
                for booking_id, details in booking_contract.reservation_mgr.bookings.items()
            ]
        }

    @app.post("/bookings")
    def create_booking(req: BookingRequest):
        try:
            booking_id = booking_contract.create_booking(req.service, req.user, req.time_slot)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"booking_id": booking_id}

    @app.post("/bookings/{booking_id}/confirm")
    def confirm_booking(booking_id: str, req: BookingAction):
        try:
            booking_contract.confirm_booking(booking_id, provider=req.provider or "")
        except (KeyError, ValueError) as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"message": "Booking confirmed"}

    @app.post("/bookings/{booking_id}/cancel")
    def cancel_booking(booking_id: str, req: BookingAction):
        try:
            booking_contract.cancel_booking(booking_id, user=req.user or "")
        except KeyError as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"message": "Booking cancelled"}

    # Transport operations
    @app.get("/api/transport")
    def list_transport():
        """List all transport requests."""
        return {
            'requests': [
                {
                    'request_id': request_id,
                    **details
                }
                for request_id, details in transport_contract.manager.requests.items()
            ]
        }

    @app.post("/transport/requests")
    def create_transport(req: TransportRequest):
        request_id = transport_contract.create_request(req.origin, req.destination, req.user)
        return {"request_id": request_id}

    @app.post("/transport/{request_id}/assign")
    def assign_transport(request_id: str, req: TransportAssignRequest):
        try:
            transport_contract.assign_vehicle(request_id, req.driver, provider=req.provider)
        except (KeyError, ValueError) as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"message": "Driver assigned"}

    @app.post("/transport/{request_id}/complete")
    def complete_transport(request_id: str, req: TransportCompleteRequest):
        try:
            transport_contract.complete_transport(request_id, provider=req.provider)
        except (KeyError, ValueError) as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"message": "Transport completed"}

    return app