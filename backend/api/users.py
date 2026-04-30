from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from datetime import datetime
from core.db import get_supabase
from core.notifications import notify_join_request_created, notify_join_request_decision
from supabase import Client
from schemas.users import (
    JoinSocietyRequest, 
    UserResponse, 
    ApproveUserRequest,
    UpdateUserRoleRequest,
    UpdateUserRequest,
    PendingUserResponse,
    UserApprovalStatusResponse
)

router = APIRouter()

@router.post("/join-request", response_model=UserResponse)
async def join_society(
    data: JoinSocietyRequest,
    db: Client = Depends(get_supabase)
):
    """Resident request to join a society using society code"""
    try:
        # Validate society code exists
        society_response = db.table('societies').select('id').eq('society_code', data.society_code).execute()
        if not society_response.data:
            raise HTTPException(status_code=404, detail="Society code not found")
        
        society_id = society_response.data[0]['id']
        
        # Check if user already exists in this society
        existing = db.table('users').select('id').eq('society_id', society_id).eq('phone', data.phone).execute()
        if existing.data:
            raise HTTPException(status_code=400, detail="User already joined this society")
        
        # Create user with is_approved=False (pending secretary approval)
        user_response = db.table('users').insert({
            'society_id': society_id,
            'phone': data.phone,
            'name': data.name,
            'flat_number': data.flat_number,
            'role': 'resident',
            'is_approved': False,
            'is_active': True,
            'preferred_language': 'en'
        }).execute()
        
        if not user_response.data:
            raise HTTPException(status_code=500, detail="Failed to create join request")
        
        # Log audit entry
        user_id = user_response.data[0]['id']
        db.table('audit_log').insert({
            'society_id': society_id,
            'user_id': user_id,
            'action': 'join_request_submitted',
            'details': {
                'phone': data.phone,
                'flat_number': data.flat_number
            }
        }).execute()

        notify_join_request_created(
            phone=data.phone,
            society_id=str(society_id),
            flat_number=data.flat_number,
            name=data.name,
        )
        
        return user_response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=list[UserResponse])
async def list_society_users(
    society_id: UUID,
    db: Client = Depends(get_supabase)
):
    """List all users in a society (Secretary role required)"""
    try:
        response = db.table('users').select('*').eq('society_id', str(society_id)).order('joined_at', desc=True).execute()
        return response.data or []
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/pending/{society_id}", response_model=list[PendingUserResponse])
async def get_pending_users(
    society_id: UUID,
    db: Client = Depends(get_supabase)
):
    """Get pending join requests for a society (Secretary role required)"""
    try:
        response = db.table('users').select('id,phone,name,flat_number,joined_at').eq(
            'society_id', str(society_id)
        ).eq('is_approved', False).order('joined_at', desc=True).execute()
        
        return response.data or []
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_id}/status", response_model=UserApprovalStatusResponse)
async def get_user_approval_status(
    user_id: UUID,
    db: Client = Depends(get_supabase)
):
    """Get approval status for resident onboarding polling."""
    try:
        response = (
            db.table('users')
            .select('id,is_approved,is_active,role,name,flat_number')
            .eq('id', str(user_id))
            .limit(1)
            .execute()
        )

        if not response.data:
            raise HTTPException(status_code=404, detail="User not found")

        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{user_id}/approve", response_model=UserResponse)
async def approve_user(
    user_id: UUID,
    data: ApproveUserRequest,
    db: Client = Depends(get_supabase)
):
    """Approve or reject a user's join request (Secretary role required)"""
    try:
        # Get user to find society_id
        user_response = db.table('users').select('*').eq('id', str(user_id)).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        user = user_response.data[0]
        society_id = user['society_id']
        
        # Update approval status
        update_response = db.table('users').update({
            'is_approved': data.approved,
            'is_active': data.approved  # Deactivate if rejected
        }).eq('id', str(user_id)).execute()
        
        # Log audit entry
        db.table('audit_log').insert({
            'society_id': society_id,
            'user_id': str(user_id),
            'action': 'join_request_approved' if data.approved else 'join_request_rejected',
            'details': {
                'rejection_reason': data.rejection_reason
            } if not data.approved else {}
        }).execute()

        notify_join_request_decision(
            phone=user.get('phone', ''),
            approved=data.approved,
            society_id=str(society_id),
            rejection_reason=data.rejection_reason,
        )
        
        return update_response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: UUID,
    data: UpdateUserRoleRequest,
    db: Client = Depends(get_supabase)
):
    """Update user role (committee member management - Secretary role required)"""
    try:
        # Validate role
        valid_roles = ['resident', 'committee', 'secretary']
        if data.role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}")
        
        # Get user to find society_id
        user_response = db.table('users').select('*').eq('id', str(user_id)).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        society_id = user_response.data[0]['society_id']
        
        # Update role
        update_response = db.table('users').update({
            'role': data.role
        }).eq('id', str(user_id)).execute()
        
        # Log audit entry
        db.table('audit_log').insert({
            'society_id': society_id,
            'user_id': str(user_id),
            'action': 'role_changed',
            'details': {
                'new_role': data.role
            }
        }).execute()
        
        return update_response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", status_code=204)
async def deactivate_user(
    user_id: UUID,
    db: Client = Depends(get_supabase)
):
    """Deactivate/remove a user (Secretary role required)"""
    try:
        # Get user to find society_id
        user_response = db.table('users').select('*').eq('id', str(user_id)).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        society_id = user_response.data[0]['society_id']
        
        # Soft delete: mark as inactive
        db.table('users').update({
            'is_active': False
        }).eq('id', str(user_id)).execute()
        
        # Log audit entry
        db.table('audit_log').insert({
            'society_id': society_id,
            'user_id': str(user_id),
            'action': 'user_deactivated',
            'details': {}
        }).execute()
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
