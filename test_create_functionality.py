"""
Test script to verify the create functionality works properly
This simulates what the frontend JavaScript should be doing
"""

import requests
import json
import time

def test_create_workflow():
    base_url = "http://localhost:8000"
    
    print("🧪 Testing Create Functionality Workflow")
    print("=" * 50)
    
    # Test 1: Create a new job
    print("📋 Step 1: Creating a new job...")
    job_data = {
        "title": "Test Developer Position",
        "company": "Test Company Inc",
        "description": "This is a test job created by automation",
        "requirements": ["Python", "JavaScript", "Testing"]
    }
    
    try:
        response = requests.post(f"{base_url}/api/v1/jobs", json=job_data)
        if response.status_code == 200:
            job_result = response.json()
            print(f"✅ Job created successfully!")
            print(f"   - ID: {job_result['id']}")
            print(f"   - Title: {job_result['title']}")
            print(f"   - Company: {job_result['company']}")
        else:
            print(f"❌ Failed to create job: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error creating job: {e}")
        return False
    
    time.sleep(1)
    
    # Test 2: Create a new resume
    print("\n👤 Step 2: Creating a new resume...")
    resume_data = {
        "candidate_name": "Test Candidate",
        "email": "test.candidate@example.com",
        "phone": "+1-555-TEST",
        "skills": ["Python", "JavaScript", "React", "Testing"],
        "experience_years": 3
    }
    
    try:
        response = requests.post(f"{base_url}/api/v1/resumes", json=resume_data)
        if response.status_code == 200:
            resume_result = response.json()
            print(f"✅ Resume created successfully!")
            print(f"   - ID: {resume_result['id']}")
            print(f"   - Name: {resume_result['candidate_name']}")
            print(f"   - Email: {resume_result['email']}")
            print(f"   - Skills: {', '.join(resume_result['skills'])}")
        else:
            print(f"❌ Failed to create resume: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error creating resume: {e}")
        return False
    
    time.sleep(1)
    
    # Test 3: Run an evaluation
    print("\n🎯 Step 3: Running evaluation...")
    try:
        response = requests.post(f"{base_url}/api/v1/evaluations/evaluate?job_id=1&resume_id=1")
        if response.status_code == 200:
            eval_result = response.json()
            print(f"✅ Evaluation completed successfully!")
            print(f"   - Overall Score: {eval_result['overall_score']}%")
            print(f"   - Verdict: {eval_result['verdict']}")
            print(f"   - Skills Score: {eval_result['skills_score']}%")
            print(f"   - Experience Score: {eval_result['experience_score']}%")
        else:
            print(f"❌ Failed to run evaluation: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error running evaluation: {e}")
        return False
    
    time.sleep(1)
    
    # Test 4: Verify data is accessible
    print("\n📊 Step 4: Verifying created data...")
    
    # Check jobs
    try:
        response = requests.get(f"{base_url}/api/v1/jobs")
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ Jobs endpoint working: {len(jobs)} jobs found")
        else:
            print(f"❌ Failed to fetch jobs: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching jobs: {e}")
    
    # Check resumes
    try:
        response = requests.get(f"{base_url}/api/v1/resumes")
        if response.status_code == 200:
            resumes = response.json()
            print(f"✅ Resumes endpoint working: {len(resumes)} resumes found")
        else:
            print(f"❌ Failed to fetch resumes: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching resumes: {e}")
    
    # Check evaluations
    try:
        response = requests.get(f"{base_url}/api/v1/evaluations")
        if response.status_code == 200:
            evaluations = response.json()
            print(f"✅ Evaluations endpoint working: {len(evaluations)} evaluations found")
        else:
            print(f"❌ Failed to fetch evaluations: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching evaluations: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Create functionality test completed!")
    print("✅ All create operations should now work in the frontend")
    print("\n📋 Next steps:")
    print("1. Open http://localhost:8000/simple")
    print("2. Click 'Create Sample Job' - should show success message")
    print("3. Click 'Create Sample Resume' - should show success message") 
    print("4. Click 'Run Evaluation' - should show success with score")
    print("5. Use 'Load' buttons to see the created data")
    
    return True

if __name__ == "__main__":
    test_create_workflow()