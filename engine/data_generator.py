from faker import Faker
import random
import string

fake = Faker()

def generate_random_data(field_type, field_name=""):
    """
    Generates random data based on field type and optionally field name hints.
    """
    field_name = field_name.lower()
    
    if "email" in field_name or field_type == "email":
        return fake.email()
    elif "password" in field_name or field_type == "password":
        return fake.password(length=12, special_chars=True, digits=True, upper_case=True, lower_case=True)
    elif "phone" in field_name or "tel" in field_name:
        return fake.phone_number()
    elif "name" in field_name:
        return fake.name()
    elif "address" in field_name:
        return fake.address()
    elif "city" in field_name:
        return fake.city()
    elif "zip" in field_name or "postcode" in field_name:
        return fake.postcode()
    elif "company" in field_name:
        return fake.company()
    elif "url" in field_name or "website" in field_name:
        return fake.url()
    
    # Generic types
    if field_type == "text":
        return fake.word()
    elif field_type == "number":
        return str(random.randint(1, 100))
    elif field_type == "date":
        return fake.date()
    
    return fake.sentence()

def generate_invalid_data(field_type):
    """
    Generates invalid data for negative testing.
    """
    if field_type == "email":
        return "invalid-email-format"
    elif field_type == "number":
        return "not-a-number"
    elif field_type == "date":
        return "invalid-date"
    return "';" # Potential SQLi or XSS payload hint
