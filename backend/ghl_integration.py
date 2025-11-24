import os
import requests
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

GHL_API_KEY = os.getenv("GHL_API_KEY")
GHL_LOCATION_ID = os.getenv("GHL_LOCATION_ID")
GHL_BASE_URL = "https://rest.gohighlevel.com/v1"

def create_or_update_contact(contact_name: str, email: str, phone: str = None):
    """
    Creates or updates a contact in GHL.
    Now uses the contact info provided by the user.
    Returns the contact ID.
    """
    headers = {
        "Authorization": f"Bearer {GHL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Search for existing contact
    search_url = f"{GHL_BASE_URL}/contacts/search/duplicate"
    
    search_payload = {
        "locationId": GHL_LOCATION_ID,
        "email": email
    }
    
    try:
        response = requests.post(search_url, json=search_payload, headers=headers)
        if response.status_code == 200 and response.json().get("contact"):
            contact_id = response.json()["contact"]["id"]
            print(f"✅ Found existing contact: {contact_id}")
            return contact_id
    except Exception as e:
        print(f"Search error: {e}")
    
    # Create new contact
    create_url = f"{GHL_BASE_URL}/contacts/"
    
    # Prepare custom fields with invoice data (if provided in extraction_data)
    custom_fields = []
    if 'vendor' in locals() and hasattr(locals().get('extraction_data'), 'get'):
        # This will be populated when called from push_to_ghl
        pass
    
    create_payload = {
        "locationId": GHL_LOCATION_ID,
        "firstName": contact_name[:50],
        "email": email,
        "phone": phone or "",
        "tags": ["construction-ai"]
    }
    
    try:
        response = requests.post(create_url, json=create_payload, headers=headers)
        response.raise_for_status()
        contact_data = response.json()
        contact_id = contact_data["contact"]["id"]
        print(f"✅ Contact created successfully: {contact_id}")
        return contact_id
    except Exception as e:
        print(f"❌ Contact creation error: {e}")
        print(f"Response status: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response body: {response.text if 'response' in locals() else 'N/A'}")
        raise e

def update_contact_custom_fields(contact_id: str, extraction_data: dict):
    """
    Updates the contact's custom fields with invoice data.
    Custom fields: Project Name, Project Cost, Vendor, Invoice Date, Description
    """
    headers = {
        "Authorization": f"Bearer {GHL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    url = f"{GHL_BASE_URL}/contacts/{contact_id}"
    
    # Format the amount safely - GHL Monetary fields expect a number or string number
    amount = extraction_data.get('amount')
    # Ensure amount is a float or int, default to 0
    if amount is None:
        amount = 0
        
    # Format date to YYYY-MM-DD if possible
    raw_date = extraction_data.get('date')
    formatted_date = raw_date
    if raw_date:
        try:
            from dateutil import parser
            dt = parser.parse(raw_date)
            formatted_date = dt.strftime("%Y-%m-%d")
        except:
            pass # Keep original if parsing fails
    
    # Map friendly names to actual GHL Custom Field IDs
    # IDs fetched from GHL API
    custom_field_map = {
        "project_name": "KHd2UwG4g24T0SR7VGlH",  # Project Name
        "project_cost": "32EGdwvxmH2veHVZ1vd7",  # Project Cost (Monetary)
        "vendor_name": "erwnPTYWiZBnSUmVVjQN",   # Vendor Name
        "invoice_date": "QN3sdQCXCKT8m6l8Fcac",  # Invoice Date
        "cost_code": "v42s8rcehOCQOWX1EXkH"      # Cost Code
    }
    
    custom_field_data = {
        "project_name": extraction_data.get('description', 'N/A'),
        "project_cost": amount,  # Send raw number for monetary field
        "vendor_name": extraction_data.get('vendor', 'N/A'),
        "invoice_date": formatted_date,
        "cost_code": extraction_data.get('cost_code_guess', 'N/A')
    }
    
    # Prepare payload
    # Note: For v1 API, we need to be careful with the structure
    # The curl test showed that {"customField": [{"id": "...", "value": "..."}]} works
    
    payload = {
        "customField": [
            {"id": custom_field_map[key], "value": value}
            for key, value in custom_field_data.items()
            if value is not None  # Only send non-None values
        ]
    }
    
    # Add email to payload as it's often required for identification in v1
    # We need to fetch the contact first to get the email if we don't have it, 
    # but since we're updating by ID, it should be fine.
    
    try:
        print(f"📝 Updating custom fields for contact: {contact_id}")
        print(f"Custom fields data: {custom_field_data}")
        print(f"Payload being sent: {json.dumps(payload, indent=2)}")
        
        response = requests.put(url, json=payload, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        
        response.raise_for_status()
        print(f"✅ Custom fields updated successfully")
        return response.json()
    except Exception as e:
        print(f"⚠️ Custom field update error: {e}")
        print(f"Response status: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response body: {response.text if 'response' in locals() else 'N/A'}")
        # Don't raise - custom fields are optional
        return None

def add_note_to_contact(contact_id: str, extraction_data: dict):
    """
    Adds a note to the contact with the invoice details.
    This is simpler and more reliable for v1 API.
    """
    headers = {
        "Authorization": f"Bearer {GHL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    url = f"{GHL_BASE_URL}/contacts/{contact_id}/notes/"
    
    # Build line items summary
    line_items_summary = "\n".join([
        f"  • {item.get('description', 'N/A')}: ${item.get('total', 0):,.2f}" if item.get('total') is not None else f"  • {item.get('description', 'N/A')}: N/A"
        for item in extraction_data.get("line_items", [])
    ])
    
    # Format amount safely
    amount = extraction_data.get('amount')
    amount_str = f"${amount:,.2f}" if amount is not None else "N/A"
    
    note_body = f"""📄 INVOICE EXTRACTED VIA CONSTRUCTION AI

Vendor: {extraction_data.get('vendor', 'Unknown')}
Date: {extraction_data.get('date', 'N/A')}
Total Amount: {amount_str}
Description: {extraction_data.get('description', 'N/A')}

LINE ITEMS:
{line_items_summary if line_items_summary else 'No line items'}

Cost Code Guess: {extraction_data.get('cost_code_guess', 'N/A')}
"""
    
    payload = {
        "body": note_body
    }
    
    try:
        print(f"📝 Attempting to create note for contact: {contact_id}")
        print(f"Note URL: {url}")
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        note_data = response.json()
        print(f"✅ Note created successfully: {note_data.get('id')}")
        return note_data
    except Exception as e:
        print(f"❌ Note creation error: {e}")
        print(f"Response status: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response body: {response.text if 'response' in locals() else 'N/A'}")
        raise e

def push_to_ghl(extraction_result: dict):
    """
    Main function to push extraction data to GHL.
    Creates a contact using provided contact info and adds a note with invoice details.
    """
    try:
        print(f"🚀 Starting GHL push...")
        print(f"FULL Extraction Payload: {json.dumps(extraction_result, indent=2, default=str)}")
        
        # Step 1: Create/Update Contact using provided info
        contact_name = extraction_result.get("contact_name", "Unknown Contact")
        contact_email = extraction_result.get("contact_email")
        contact_phone = extraction_result.get("contact_phone", "")
        
        print(f"Contact info - Name: {contact_name}, Email: {contact_email}, Phone: {contact_phone}")
        
        if not contact_email:
            print("❌ No contact email provided")
            return {
                "success": False,
                "error": "Contact email is required",
                "message": "Failed to push to GoHighLevel: Email required"
            }
        
        print(f"📞 Creating/finding contact...")
        contact_id = create_or_update_contact(contact_name, contact_email, contact_phone)
        print(f"✅ Contact ID: {contact_id}")
        
        # Step 2: Update Custom Fields
        print(f"📋 Updating custom fields...")
        update_contact_custom_fields(contact_id, extraction_result)
        
        # Step 3: Add Note with Invoice Details
        print(f"📝 Adding note to contact...")
        note = add_note_to_contact(contact_id, extraction_result)
        print(f"✅ Note created: {note.get('id')}")
        
        return {
            "success": True,
            "contact_id": contact_id,
            "note_id": note.get("id"),
            "message": "Successfully pushed to GoHighLevel"
        }
    except Exception as e:
        print(f"❌ Exception in push_to_ghl: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to push to GoHighLevel: {str(e)}"
        }
