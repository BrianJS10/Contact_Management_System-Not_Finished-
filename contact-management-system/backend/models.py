from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List
import json
import uuid


@dataclass
class Contact:
    """Contact class representing a contact in the system"""
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    created_at: str = None
    updated_at: str = None
    
    def __post_init__(self):
        """Generate timestamps if not provided"""
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.updated_at is None:
            self.updated_at = datetime.now().isoformat()
    
    @classmethod
    def create_new(cls, name: str, phone: str, email: str = None, address: str = None) -> 'Contact':
        """Create a new contact with generated ID"""
        return cls(
            id=str(uuid.uuid4()),
            name=name,
            phone=phone,
            email=email,
            address=address
        )
    
    def to_dict(self) -> dict:
        """Convert contact to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Contact':
        """Create contact from dictionary"""
        return cls(**data)
    
    def update(self, name: str = None, phone: str = None, email: str = None, address: str = None):
        """Update contact details"""
        if name is not None:
            self.name = name
        if phone is not None:
            self.phone = phone
        if email is not None:
            self.email = email
        if address is not None:
            self.address = address
        self.updated_at = datetime.now().isoformat()


class ContactManager:
    """Contact manager class for handling contact operations"""
    
    def __init__(self, file_path: str = "contacts.json"):
        self.file_path = file_path
        self.contacts: List[Contact] = []
        self.load_contacts()
    
    def load_contacts(self):
        """Load contacts from file"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                self.contacts = [Contact.from_dict(contact_data) for contact_data in data]
        except FileNotFoundError:
            self.contacts = []
        except json.JSONDecodeError:
            self.contacts = []
    
    def save_contacts(self):
        """Save contacts to file"""
        with open(self.file_path, 'w', encoding='utf-8') as file:
            json.dump([contact.to_dict() for contact in self.contacts], file, indent=2, ensure_ascii=False)
    
    def add_contact(self, name: str, phone: str, email: str = None, address: str = None) -> Contact:
        """Add a new contact"""
        contact = Contact.create_new(name, phone, email, address)
        self.contacts.append(contact)
        self.save_contacts()
        return contact
    
    def get_all_contacts(self) -> List[Contact]:
        """Get all contacts"""
        return self.contacts
    
    def search_by_name(self, query: str) -> List[Contact]:
        """Search contacts by name (case-insensitive)"""
        query = query.lower()
        return [contact for contact in self.contacts if query in contact.name.lower()]
    
    def search_by_phone(self, query: str) -> List[Contact]:
        """Search contacts by phone number"""
        return [contact for contact in self.contacts if query in contact.phone]
    
    def search(self, query: str) -> List[Contact]:
        """Search contacts by name or phone"""
        name_results = self.search_by_name(query)
        phone_results = self.search_by_phone(query)
        
        # Combine results and remove duplicates
        all_results = name_results + phone_results
        unique_results = []
        seen_ids = set()
        
        for contact in all_results:
            if contact.id not in seen_ids:
                unique_results.append(contact)
                seen_ids.add(contact.id)
        
        return unique_results
    
    def get_contact_by_id(self, contact_id: str) -> Optional[Contact]:
        """Get contact by ID"""
        for contact in self.contacts:
            if contact.id == contact_id:
                return contact
        return None
    
    def update_contact(self, contact_id: str, name: str = None, phone: str = None, 
                      email: str = None, address: str = None) -> Optional[Contact]:
        """Update contact by ID"""
        contact = self.get_contact_by_id(contact_id)
        if contact:
            contact.update(name, phone, email, address)
            self.save_contacts()
            return contact
        return None
    
    def delete_contact(self, contact_id: str) -> bool:
        """Delete contact by ID"""
        for i, contact in enumerate(self.contacts):
            if contact.id == contact_id:
                del self.contacts[i]
                self.save_contacts()
                return True
        return False
