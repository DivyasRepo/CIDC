"""
Realistic Test Data Generator
Generates contextually appropriate dummy data for medical form fields
"""

import random
from datetime import datetime, timedelta
from typing import Dict, List, Any


class DataGenerator:
    """Generate realistic test data for all field types"""
    
    FIRST_NAMES = [
        "John", "Jane", "Michael", "Emily", "David", "Sarah", "Robert", "Jessica",
        "James", "Maria", "William", "Lisa", "Richard", "Jennifer", "Joseph", "Karen",
        "Thomas", "Nancy", "Charles", "Betty", "Daniel", "Margaret", "Matthew", "Sandra"
    ]
    
    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White"
    ]
    
    CITIES = [
        "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
        "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville",
        "Fort Worth", "Columbus", "Charlotte", "San Francisco", "Indianapolis", "Seattle", "Denver"
    ]
    
    STATES = [
        "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
        "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
        "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
        "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
        "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
    ]
    
    OCCUPATIONS = [
        "Software Engineer", "Doctor", "Nurse", "Accountant", "Teacher", "Manager",
        "Sales Representative", "Electrician", "Plumber", "Carpenter", "Mechanic",
        "Chef", "Lawyer", "Consultant", "Analyst", "Administrator", "Clerk"
    ]
    
    PHARMACIES = [
        "CVS Pharmacy", "Walgreens", "Rite Aid", "Kroger Pharmacy", "Target Pharmacy",
        "Walmart Pharmacy", "Amazon Pharmacy", "Local Pharmacy"
    ]
    
    MEDICATIONS = [
        "Lisinopril 10mg", "Metformin 500mg", "Atorvastatin 20mg", "Omeprazole 20mg",
        "Ibuprofen 400mg", "Sertraline 50mg", "Levothyroxine 75mcg", "Amlodipine 5mg",
        "Aspirin 81mg", "Simvastatin 20mg"
    ]
    
    ALLERGIES = [
        "Penicillin (Rash)", "Peanuts (Anaphylaxis)", "Shellfish (Swelling)",
        "Latex (Rash)", "Sulfa (Rash)", "Iodine (Swelling)"
    ]
    
    CONDITIONS = {
        "Diabetes": ["Type 1", "Type 2", "Gestational"],
        "Hypertension": ["Stage 1", "Stage 2"],
        "Asthma": ["Mild", "Moderate", "Severe"],
        "Arthritis": ["Rheumatoid", "Osteoarthritis"],
    }
    
    def __init__(self):
        """Initialize generator with seed for reproducibility"""
        random.seed(None)
    
    def generate_name(self) -> str:
        """Generate realistic name"""
        return f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
    
    def generate_first_name(self) -> str:
        """Generate first name"""
        return random.choice(self.FIRST_NAMES)
    
    def generate_last_name(self) -> str:
        """Generate last name"""
        return random.choice(self.LAST_NAMES)
    
    def generate_dob(self) -> str:
        """Generate date of birth (18-75 years old)"""
        today = datetime.now()
        birth = today - timedelta(days=random.randint(18*365, 75*365))
        return birth.strftime("%m/%d/%Y")
    
    def generate_phone(self) -> str:
        """Generate phone number"""
        return f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"
    
    def generate_email(self) -> str:
        """Generate email address"""
        name = self.generate_name().lower().replace(" ", ".")
        domains = ["gmail.com", "yahoo.com", "outlook.com", "email.com"]
        return f"{name}@{random.choice(domains)}"
    
    def generate_address(self) -> str:
        """Generate street address"""
        street_num = random.randint(100, 9999)
        street_names = ["Main", "Oak", "Maple", "Elm", "Pine", "Cedar", "Birch", "Walnut"]
        street_type = ["St", "Ave", "Rd", "Ln", "Way", "Blvd"]
        return f"{street_num} {random.choice(street_names)} {random.choice(street_type)}"
    
    def generate_city(self) -> str:
        """Generate city"""
        return random.choice(self.CITIES)
    
    def generate_state(self) -> str:
        """Generate state"""
        return random.choice(self.STATES)
    
    def generate_zip(self) -> str:
        """Generate zip code"""
        return f"{random.randint(10000, 99999)}"
    
    def generate_occupation(self) -> str:
        """Generate occupation"""
        return random.choice(self.OCCUPATIONS)
    
    def generate_medication_list(self) -> str:
        """Generate list of medications"""
        num_meds = random.randint(1, 4)
        meds = random.sample(self.MEDICATIONS, min(num_meds, len(self.MEDICATIONS)))
        return ", ".join(meds)
    
    def generate_allergy_list(self) -> str:
        """Generate list of allergies"""
        if random.random() < 0.3:
            return "NKDA"  # No Known Drug Allergies
        num_allergies = random.randint(1, 2)
        allergies = random.sample(self.ALLERGIES, min(num_allergies, len(self.ALLERGIES)))
        return ", ".join(allergies)
    
    def generate_procedure_list(self) -> str:
        """Generate surgical procedures"""
        procedures = ["Appendectomy", "Tonsillectomy", "Knee Arthroscopy", "Cataract Surgery"]
        if random.random() < 0.4:
            return "None"
        num_proc = random.randint(1, 2)
        proc = random.sample(procedures, min(num_proc, len(procedures)))
        return ", ".join(proc)
    
    def generate_chief_complaint(self) -> str:
        """Generate chief complaint"""
        complaints = [
            "Cough for 1 week",
            "Headache and fever",
            "Lower back pain",
            "Chest discomfort",
            "Shortness of breath",
            "Nausea and vomiting",
            "Joint pain",
            "Annual checkup"
        ]
        return random.choice(complaints)
    
    def generate_duration(self) -> str:
        """Generate symptom duration"""
        durations = ["1 week", "2 weeks", "1 month", "3 months", "6 months", "1 year"]
        return random.choice(durations)
    
    def generate_phone_formatted(self) -> str:
        """Generate formatted pharmacy phone"""
        return self.generate_phone()
    
    def generate_date(self) -> str:
        """Generate current date"""
        return datetime.now().strftime("%m/%d/%Y")
    
    def generate_checkbox_group(self, field_name: str) -> Dict[str, bool]:
        """
        Generate appropriate boolean values for checkbox groups.
        Returns dict with checkbox labels and boolean values.
        """
        field_lower = field_name.lower()
        
        # Gender checkboxes
        if "gender" in field_lower or "sex" in field_lower:
            gender = random.choice(["Male", "Female"])
            return {
                "Male": gender == "Male",
                "Female": gender == "Female",
                "Other": False
            }
        
        # Medical condition checkboxes
        conditions = ["Diabetes", "Hypertension", "Asthma", "Heart Disease", "Cancer"]
        for condition in conditions:
            if condition.lower() in field_lower:
                # Random: 30% have the condition
                return {condition: random.random() < 0.3}
        
        # Tobacco/Alcohol/Drugs
        if "tobacco" in field_lower or "smoking" in field_lower:
            return {"Current": random.random() < 0.2, "Former": random.random() < 0.3, "Never": random.random() < 0.5}
        
        if "alcohol" in field_lower:
            return {"Yes": random.random() < 0.6, "No": random.random() < 0.4}
        
        if "drug" in field_lower or "substance" in field_lower:
            return {"Yes": random.random() < 0.05, "No": random.random() < 0.95}
        
        # Default: random boolean
        return {"Checked": random.random() < 0.5}
    
    def fill_field(self, field_name: str, category: str = "") -> Any:
        """
        Smart field filler that generates contextually appropriate data.
        """
        field_lower = field_name.lower()
        
        # Patient Information fields
        if "name" in field_lower and "patient" in field_lower.lower() or field_lower == "name":
            if "first" in field_lower:
                return self.generate_first_name()
            elif "last" in field_lower:
                return self.generate_last_name()
            else:
                return self.generate_name()
        
        if "dob" in field_lower or "date of birth" in field_lower:
            return self.generate_dob()
        
        if "gender" in field_lower or field_lower == "sex":
            return random.choice(["Male", "Female"])
        
        if "address" in field_lower and "pharmacy" not in field_lower:
            return self.generate_address()
        
        if "city" in field_lower:
            return self.generate_city()
        
        if "state" in field_lower or field_lower == "st.":
            return self.generate_state()
        
        if "zip" in field_lower:
            return self.generate_zip()
        
        if "phone" in field_lower:
            return self.generate_phone()
        
        if "email" in field_lower:
            return self.generate_email()
        
        if "emergency contact" in field_lower:
            return self.generate_name()
        
        if "relationship" in field_lower:
            return random.choice(["Spouse", "Child", "Parent", "Sibling", "Friend"])
        
        # Insurance fields
        if "provider" in field_lower or "insurance company" in field_lower:
            return random.choice(["Blue Cross", "Aetna", "UnitedHealth", "Cigna", "Anthem"])
        
        if "policy" in field_lower or "policy number" in field_lower:
            return f"POL{random.randint(100000, 999999)}"
        
        if "group" in field_lower:
            return f"GRP{random.randint(10000, 99999)}"
        
        if "member" in field_lower:
            return f"MEM{random.randint(100000, 999999)}"
        
        if "policyholder" in field_lower:
            return self.generate_name()
        
        # Medical History
        if "medication" in field_lower:
            return self.generate_medication_list()
        
        if "allerg" in field_lower:
            return self.generate_allergy_list()
        
        if "surgery" in field_lower or "procedure" in field_lower:
            return self.generate_procedure_list()
        
        # Reason for Visit
        if "complaint" in field_lower or "reason" in field_lower:
            return self.generate_chief_complaint()
        
        if "duration" in field_lower:
            return self.generate_duration()
        
        if "severity" in field_lower:
            return random.choice(["Mild", "Moderate", "Severe"])
        
        # Lifestyle
        if "occupation" in field_lower or "employment" in field_lower:
            return self.generate_occupation()
        
        # Pharmacy
        if "pharmacy" in field_lower:
            if "name" in field_lower:
                return random.choice(self.PHARMACIES)
            elif "phone" in field_lower:
                return self.generate_phone()
            elif "address" in field_lower:
                return f"{self.generate_address()}, {self.generate_city()}, {self.generate_state()}"
        
        # Signature
        if "signature" in field_lower:
            return self.generate_name()
        
        if "date" in field_lower:
            return self.generate_date()
        
        # Default
        return f"Sample {field_name}"
