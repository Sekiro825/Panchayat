from typing import Optional


def notify_join_request_created(*, phone: str, society_id: str, flat_number: str, name: Optional[str] = None) -> None:
    """Prototype notification hook for secretary alerts on new join requests."""
    # Placeholder for FCM/SMS provider integration in later sessions.
    print(
        f"[notification] join_request_created phone={phone} society_id={society_id} "
        f"flat={flat_number} name={name or ''}"
    )


def notify_join_request_decision(*, phone: str, approved: bool, society_id: str, rejection_reason: Optional[str] = None) -> None:
    """Prototype notification hook for resident alerts on approval/rejection."""
    decision = "approved" if approved else "rejected"
    print(
        f"[notification] join_request_{decision} phone={phone} society_id={society_id} "
        f"reason={rejection_reason or ''}"
    )
