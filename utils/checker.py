# utils/checker.py
# This file checks if a job is fake or real

# These are words that appear in FAKE jobs
FAKE_KEYWORDS = [
    "registration fee", "pay now", "buy kit",
    "work from home", "direct selection",
    "no interview", "urgent hiring",
    "whatsapp only", "limited seats",
    "earn daily", "part time earn",
    "data entry", "copy paste work",
    "send aadhaar", "send pan card",
    "training fee", "refundable deposit",
    "no experience needed", "salary negotiable",
    "immediate joining", "100% placement"
]

# These email domains are used by real companies
REAL_DOMAINS = [
    "tcs.com", "infosys.com", "wipro.com",
    "hcl.com", "accenture.com", "cognizant.com",
    "capgemini.com", "ibm.com", "oracle.com"
]

# These are fake/personal email domains
FAKE_DOMAINS = [
    "gmail.com", "yahoo.com", "hotmail.com",
    "rediffmail.com", "outlook.com", "ymail.com"
]


def check_keywords(text):
    """
    Check if job text contains fake keywords
    Returns: list of found fake keywords
    """
    text_lower = text.lower()
    found = []
    
    for keyword in FAKE_KEYWORDS:
        if keyword in text_lower:
            found.append(keyword)
    
    return found


def check_email(text):
    """
    Find email in text and check if domain is suspicious
    Returns: dict with email info
    """
    import re
    
    # Find email in text
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    
    if not emails:
        return {"found": False, "suspicious": False}
    
    email = emails[0]
    domain = email.split('@')[1].lower()
    
    is_suspicious = domain in FAKE_DOMAINS
    
    return {
        "found": True,
        "email": email,
        "domain": domain,
        "suspicious": is_suspicious
    }


def check_salary(text):
    """
    Check if salary mentioned is unrealistic
    Returns: dict with salary info
    """
    import re
    
    # Look for salary patterns like ₹50,000 or Rs 50000 or 50k
    patterns = [
        r'₹\s*(\d+[,\d]*)',
        r'rs\.?\s*(\d+[,\d]*)',
        r'inr\s*(\d+[,\d]*)',
        r'(\d+)k\s*per\s*month',
        r'(\d+),000\s*per\s*month'
    ]
    
    text_lower = text.lower()
    
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            salary_str = match.group(1).replace(',', '')
            try:
                salary = int(salary_str)
                
                # If salary number looks like it's in thousands
                if salary < 1000:
                    salary = salary * 1000
                
                # For freshers, realistic range is 15000 to 50000
                if salary > 80000:
                    return {
                        "found": True,
                        "amount": salary,
                        "suspicious": True,
                        "reason": f"₹{salary:,} per month is very high for a fresher"
                    }
                else:
                    return {
                        "found": True,
                        "amount": salary,
                        "suspicious": False
                    }
            except:
                pass
    
    return {"found": False, "suspicious": False}


def calculate_trust_score(keywords_found, email_info, salary_info):
    """
    Calculate trust score out of 100
    Higher score = more trustworthy
    Lower score = more likely fake
    """
    score = 100  # Start with full trust
    reasons = []  # List of why we deducted points
    
    # Deduct for each fake keyword found
    if len(keywords_found) > 0:
        deduction = min(len(keywords_found) * 10, 40)
        score -= deduction
        reasons.append(f"Found {len(keywords_found)} suspicious words: {', '.join(keywords_found[:3])}")
    
    # Deduct for suspicious email
    if email_info.get("suspicious"):
        score -= 25
        reasons.append(f"Personal email used ({email_info.get('email')}) — real companies use official domains")
    
    if not email_info.get("found"):
        score -= 10
        reasons.append("No contact email found in job posting")
    
    # Deduct for unrealistic salary
    if salary_info.get("suspicious"):
        score -= 15
        reasons.append(salary_info.get("reason", "Salary seems unrealistic"))
    
    # Make sure score doesn't go below 0
    score = max(0, score)
    
    # Decide verdict based on score
    if score >= 70:
        verdict = "LIKELY REAL"
        color = "green"
        emoji = "✅"
    elif score >= 40:
        verdict = "SUSPICIOUS"
        color = "orange"
        emoji = "⚠️"
    else:
        verdict = "LIKELY FAKE"
        color = "red"
        emoji = "🔴"
    
    return {
        "score": score,
        "verdict": verdict,
        "color": color,
        "emoji": emoji,
        "reasons": reasons
    }


def analyze_job(job_text):
    """
    MAIN FUNCTION — analyzes a job posting
    Call this from app.py
    Returns complete analysis result
    """
    # Run all checks
    keywords_found = check_keywords(job_text)
    email_info = check_email(job_text)
    salary_info = check_salary(job_text)
    
    # Calculate final trust score
    result = calculate_trust_score(keywords_found, email_info, salary_info)
    
    # Add raw check results to final result
    result["keywords_found"] = keywords_found
    result["email_info"] = email_info
    result["salary_info"] = salary_info
    result["job_text"] = job_text[:500]  # Store first 500 chars only
    
    return result