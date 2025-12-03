"""
Smart Field Detection and Processing Module
Intelligently detects field types, groups checkboxes, and categorizes fields
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any
import math


@dataclass
class Coordinates:
    """Represents bounding box coordinates"""
    x0: float
    y0: float
    x1: float
    y1: float
    
    def width(self) -> float:
        """Calculate width"""
        return abs(self.x1 - self.x0)
    
    def height(self) -> float:
        """Calculate height"""
        return abs(self.y1 - self.y0)
    
    def center(self) -> Tuple[float, float]:
        """Get center coordinates"""
        return (
            (self.x0 + self.x1) / 2,
            (self.y0 + self.y1) / 2
        )
    
    def distance_to(self, other: 'Coordinates') -> float:
        """Calculate Euclidean distance to another coordinate"""
        x1, y1 = self.center()
        x2, y2 = other.center()
        return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


class SmartFieldMatcher:
    """Intelligent field label matching using pattern database"""
    
    FIELD_DATABASE = {
        "Patient Information": {
            "Name": ["name", "patient name", "full name", "last name", "first name"],
            "Date of Birth": ["dob", "date of birth", "birth date", "d.o.b", "birth"],
            "Gender": ["gender", "sex", "male", "female", "other"],
            "Address": ["address", "street address", "residence", "street"],
            "City": ["city", "town", "municipality"],
            "State": ["state", "province", "st.", "state/province"],
            "Zip Code": ["zip", "zip code", "postal code", "zipcode", "postcode"],
            "Phone": ["phone", "phone number", "telephone", "contact number", "mobile"],
            "Email": ["email", "e-mail", "email address", "e mail"],
            "Emergency Contact": ["emergency contact", "emergency", "contact name", "emergency contact name"],
            "Relationship": ["relationship", "relation to patient", "relationship to patient"],
            "Pronouns": ["pronouns", "preferred pronouns"],
            "Header Information": ["header", "header information", "form header"],
        },
        "Insurance Information": {
            "Provider": ["insurance provider", "insurance company", "insurer", "insurance", "carrier"],
            "Policy Number": ["policy number", "policy #", "policy", "policy no"],
            "Group Number": ["group number", "group #", "group", "group no"],
            "Policyholder Name": ["policyholder", "policy holder", "insured name", "insured"],
            "Member ID": ["member id", "member number", "subscriber id", "subscriber"],
            "Effective Date": ["effective date", "coverage date", "effective"],
            "Insurance Details": ["insurance details", "insurance information"],
        },
        "Reason for Visit": {
            "Chief Complaint": ["chief complaint", "complaint", "reason for visit", "reason"],
            "Duration": ["duration", "how long", "length of time"],
            "Treated Before": ["treated before", "previous treatment", "seen before"],
            "Severity": ["severity", "severity level", "pain level"],
        },
        "Medical History": {
            "Diabetes": ["diabetes", "diabetic"],
            "Hypertension": ["hypertension", "high blood pressure", "bp", "blood pressure"],
            "Heart Disease": ["heart disease", "heart condition", "cardiac", "coronary"],
            "Asthma": ["asthma", "asthmatic"],
            "Cancer": ["cancer", "malignancy", "oncology"],
            "Stroke": ["stroke", "tia", "cerebrovascular"],
            "Arthritis": ["arthritis", "joint disease"],
            "Thyroid": ["thyroid", "hypothyroid", "hyperthyroid"],
            "Kidney Disease": ["kidney", "renal", "kidney disease"],
            "Liver Disease": ["liver", "hepatic", "liver disease"],
            "Medications": ["medications", "current medications", "drugs", "medicines"],
            "Allergies": ["allergies", "drug allergies", "allergy"],
            "Surgeries": ["surgeries", "surgery", "surgical history", "procedures"],
        },
        "Lifestyle": {
            "Tobacco": ["tobacco", "smoking", "cigarette", "nicotine", "smoker"],
            "Alcohol": ["alcohol", "drinking", "drinks"],
            "Drugs": ["drugs", "substance use", "illicit drugs"],
            "Occupation": ["occupation", "job", "work", "employment"],
        },
        "Pharmacy": {
            "Pharmacy Name": ["pharmacy name", "pharmacy", "pharmacist"],
            "Pharmacy Phone": ["pharmacy phone", "pharmacy number"],
            "Pharmacy Address": ["pharmacy address"],
        },
        "Signature": {
            "Signature": ["signature", "sign", "patient signature"],
            "Date": ["date", "signature date", "today"],
        },
    }
    
    @classmethod
    def match_label(cls, label: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Match a field label to category and field name.
        Returns (category, field_name) or (None, None) if no match found.
        """
        if not label or label.lower() in ["undefined", "other", "unknown"]:
            return None, None
        
        label_lower = label.lower().strip()
        best_match = None
        best_score = 0
        best_category = None
        
        for category, fields in cls.FIELD_DATABASE.items():
            for field_name, keywords in fields.items():
                for keyword in keywords:
                    keyword_lower = keyword.lower()
                    
                    # Exact match gets highest score
                    if label_lower == keyword_lower:
                        return category, field_name
                    
                    # Check for keyword in label
                    if keyword_lower in label_lower:
                        # Score based on keyword length (longer = more specific)
                        score = len(keyword)
                        if score > best_score:
                            best_score = score
                            best_match = field_name
                            best_category = category
        
        if best_match and best_score > 0:
            return best_category, best_match
        
        return None, None
    
    @classmethod
    def infer_from_coordinates(cls, x: float, y: float, page_height: float = 800) -> Tuple[Optional[str], Optional[str]]:
        """
        Infer field type from coordinates on page.
        Maps typical form layout sections to field categories.
        X coordinate also helps: left=patient info, middle=insurance, right=medical history
        """
        # Normalize coordinates (assume typical page width ~600)
        page_width = 600
        x_ratio = x / page_width if page_width > 0 else 0
        y_ratio = y / page_height if page_height > 0 else 0
        
        # Determine primary category by vertical position
        if y_ratio < 0.15:
            # Top section (0-15%): Patient Information
            return "Patient Information", "Header Information"
        elif y_ratio < 0.25:
            # Upper section (15-25%): Patient Information
            return "Patient Information", "Contact Information"
        elif y_ratio < 0.35:
            # Upper-mid (25-35%): Insurance Information
            return "Insurance Information", "Policy Details"
        elif y_ratio < 0.50:
            # Middle (35-50%): Insurance & Reason for Visit
            if x_ratio > 0.6:
                return "Insurance Information", "Insurance Details"
            else:
                return "Reason for Visit", "Visit Information"
        elif y_ratio < 0.65:
            # Mid-lower (50-65%): Medical History
            return "Medical History", "Health History"
        elif y_ratio < 0.80:
            # Lower (65-80%): Medical History & Lifestyle
            if x_ratio < 0.3:
                return "Medical History", "Conditions"
            else:
                return "Lifestyle", "Health Habits"
        else:
            # Bottom (80%+): Signature Section
            return "Signature", "Signature Section"


class FormProcessor:
    """Main form processing engine"""
    
    def __init__(self):
        self.matcher = SmartFieldMatcher()
    
    def _is_checkbox(self, field: Dict[str, Any]) -> bool:
        """
        Detect if a field is a checkbox.
        Checkboxes are typically:
        1. Very small (width and height < 25px)
        2. Have specific flag values (49152, 49154 indicate checkboxes)
        """
        coords = field.get("coordinates", {})
        if not coords:
            return False
        
        # Check size-based detection
        width = abs(coords.get("x1", 0) - coords.get("x0", 0))
        height = abs(coords.get("y1", 0) - coords.get("y0", 0))
        
        if width < 25 and height < 25:
            return True
        
        # Check flag-based detection
        flags = field.get("field_flags", 0)
        if flags in [49152, 49154]:
            return True
        
        return False
    
    def _group_checkboxes(self, fields: List[Dict[str, Any]], proximity_threshold: float = 80) -> Dict[str, List[Dict[str, Any]]]:
        """
        Group checkboxes by spatial proximity.
        Checkboxes within proximity_threshold pixels are grouped together.
        Returns dict with group label as key and list of checkbox objects as value.
        """
        checkboxes = [f for f in fields if self._is_checkbox(f)]
        grouped = {}
        processed = set()
        
        for i, checkbox in enumerate(checkboxes):
            if i in processed:
                continue
            
            coords_i = Coordinates(**checkbox.get("coordinates", {}))
            group = [checkbox]
            processed.add(i)
            
            # Find nearby checkboxes (both horizontally and vertically aligned)
            for j, other_checkbox in enumerate(checkboxes):
                if j <= i or j in processed:
                    continue
                
                coords_j = Coordinates(**other_checkbox.get("coordinates", {}))
                distance = coords_i.distance_to(coords_j)
                
                if distance < proximity_threshold:
                    group.append(other_checkbox)
                    processed.add(j)
            
            # Use group label as key (from first checkbox in group)
            group_label = group[0].get("field_label", f"Checkbox Group {i}")
            grouped[group_label] = group
        
        return grouped
    
    def _convert_checkbox_group_to_dict(self, checkbox_group: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Convert a list of checkbox objects into a dictionary format.
        Each checkbox becomes a key with boolean value indicating if checked.
        Example: [{"field_label": "Male", "field_value": "On"}, ...] 
                 -> {"Male": true, "Female": false, ...}
        """
        checkbox_dict = {}
        for checkbox in checkbox_group:
            label = checkbox.get("field_label", "").strip()
            # Check if checkbox is marked "On" or similar (indicating checked)
            value = checkbox.get("field_value", "").strip().lower()
            is_checked = value in ["on", "yes", "true", "checked", "x"]
            
            if label:
                checkbox_dict[label] = is_checked
        
        return checkbox_dict
    
    def process(self, form_data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Process form JSON and return hierarchical structure.
        Input: Raw form JSON from PDF extraction
        Output: Hierarchical dict with 7 categories
        """
        # Initialize hierarchy
        hierarchy = {
            "Patient Information": {},
            "Insurance Information": {},
            "Reason for Visit": {},
            "Medical History": {},
            "Lifestyle": {},
            "Pharmacy": {},
            "Signature": {},
        }
        
        # Extract all fields from all pages
        all_fields = []
        pages = form_data.get("pages", [])
        for page in pages:
            fields = page.get("fields", [])
            all_fields.extend(fields)
        
        # Separate checkboxes and text fields
        text_fields = [f for f in all_fields if not self._is_checkbox(f)]
        checkbox_fields = [f for f in all_fields if self._is_checkbox(f)]
        
        # Process text fields
        undefined_counter = 0
        for field in text_fields:
            label = field.get("field_label", "").strip()
            category, field_name = self.matcher.match_label(label)
            
            # If label match failed, try coordinate-based inference
            if not category or not field_name:
                coords = field.get("coordinates", {})
                if coords:
                    category, field_name = self.matcher.infer_from_coordinates(
                        coords.get("x0", 0),
                        coords.get("y0", 0)
                    )
            
            # If still no match and label is empty/undefined, use coordinate inference
            if (not field_name or field_name == "undefined" or label.lower() == "undefined"):
                coords = field.get("coordinates", {})
                if coords:
                    category, field_name = self.matcher.infer_from_coordinates(
                        coords.get("x0", 0),
                        coords.get("y0", 0),
                        page_height=800  # Standard page height
                    )
            
            # Last resort: create a meaningful field name from available info
            if not field_name or field_name == "undefined":
                field_type = field.get("type", "Text")
                undefined_counter += 1
                field_name = f"{field_type} Field {undefined_counter}"
                if not category:
                    category = "Patient Information"
            
            # Ensure category exists
            if category not in hierarchy:
                hierarchy[category] = {}
            
            if field_name not in hierarchy[category]:
                hierarchy[category][field_name] = field
            else:
                # If field already exists, keep the one with non-empty value
                if field.get("field_value", ""):
                    hierarchy[category][field_name] = field
        
        # Process checkbox groups
        grouped_checkboxes = self._group_checkboxes(checkbox_fields)
        for group_label, checkbox_group in grouped_checkboxes.items():
            # Skip processing "undefined" group labels
            clean_label = group_label.strip().lower() if group_label else ""
            if clean_label == "undefined" or not group_label:
                # Try to infer category from first checkbox's coordinates
                if checkbox_group:
                    first_coords = checkbox_group[0].get("coordinates", {})
                    category, field_name = self.matcher.infer_from_coordinates(
                        first_coords.get("x0", 0),
                        first_coords.get("y0", 0)
                    )
                    field_name = f"Checkbox Group {group_label}" if group_label else "Checkbox Group"
                else:
                    category = "Patient Information"
                    field_name = "Checkbox Group"
            else:
                category, field_name = self.matcher.match_label(group_label)
                if not category or not field_name:
                    category = "Patient Information"
                    field_name = group_label
            
            # Ensure category exists
            if category not in hierarchy:
                hierarchy[category] = {}
            
            # Create dual format: 
            # 1. Summary dict with checkbox labels and their boolean states
            checkbox_summary = self._convert_checkbox_group_to_dict(checkbox_group)
            hierarchy[category][field_name] = checkbox_summary
            
            # 2. Raw list of full checkbox objects
            hierarchy[category][f"{field_name}_raw"] = checkbox_group
        
        # Remove empty categories
        hierarchy = {k: v for k, v in hierarchy.items() if v}
        
        return hierarchy
