from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
import random
import string
from core.db import get_supabase
from supabase import Client
from schemas.societies import CreateSocietyRequest, SocietyResponse, UpdateSocietyRequest

router = APIRouter()

def generate_society_code(length: int = 6) -> str:
    """Generate a unique 6-character society code (alphanumeric uppercase)"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@router.post("/", response_model=SocietyResponse)
async def create_society(
    data: CreateSocietyRequest,
    db: Client = Depends(get_supabase)
):
    """Create a new society (Secretary role required)"""
    try:
        # Generate unique society code
        society_code = generate_society_code()
        
        # Ensure uniqueness by checking if code exists
        existing = db.table('societies').select('id').eq('society_code', society_code).execute()
        while existing.data:
            society_code = generate_society_code()
            existing = db.table('societies').select('id').eq('society_code', society_code).execute()
        
        # Insert society
        response = db.table('societies').insert({
            'name': data.name,
            'address': data.address,
            'city': data.city,
            'pincode': data.pincode,
            'total_flats': data.total_flats,
            'society_code': society_code,
            'subscription_tier': 'free',
            'is_active': True
        }).execute()
        
        if not response.data:
            raise HTTPException(status_code=500, detail="Failed to create society")
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{society_id}", response_model=SocietyResponse)
async def get_society(
    society_id: UUID,
    db: Client = Depends(get_supabase)
):
    """Get society details by ID"""
    try:
        response = db.table('societies').select('*').eq('id', str(society_id)).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Society not found")
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/code/{society_code}", response_model=SocietyResponse)
async def get_society_by_code(
    society_code: str,
    db: Client = Depends(get_supabase)
):
    """Get society details by code (for resident join flow)"""
    try:
        response = db.table('societies').select('*').eq('society_code', society_code).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Society not found")
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{society_id}", response_model=SocietyResponse)
async def update_society(
    society_id: UUID,
    data: UpdateSocietyRequest,
    db: Client = Depends(get_supabase)
):
    """Update society details (Secretary role required)"""
    try:
        # Build update payload (only include non-None fields)
        update_data = {}
        if data.name is not None:
            update_data['name'] = data.name
        if data.address is not None:
            update_data['address'] = data.address
        if data.pincode is not None:
            update_data['pincode'] = data.pincode
        if data.total_flats is not None:
            update_data['total_flats'] = data.total_flats
        if data.subscription_tier is not None:
            update_data['subscription_tier'] = data.subscription_tier
        if data.is_active is not None:
            update_data['is_active'] = data.is_active
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        response = db.table('societies').update(update_data).eq('id', str(society_id)).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Society not found")
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
