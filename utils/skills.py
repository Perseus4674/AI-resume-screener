def extract_skills(text, skills_list):
    found = [skill for skill in skills_list if skill in text.lower()]
    missing = [skill for skill in skills_list if skill not in text.lower()]
    return found, missing
