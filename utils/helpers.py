import streamlit as st
import json
import os
import re
from datetime import datetime, date
from fuzzywuzzy import fuzz
from typing import Dict, List, Any, Optional

def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'login'
    if 'roadmap_generated' not in st.session_state:
        st.session_state.roadmap_generated = False
    if 'skill_analysis_done' not in st.session_state:
        st.session_state.skill_analysis_done = False

def logout_user():
    """Logout user and clear session state"""
    st.session_state.logged_in = False
    st.session_state.user_email = None
    st.session_state.user_name = None
    st.session_state.current_page = 'login'
    st.session_state.roadmap_generated = False
    st.session_state.skill_analysis_done = False

def save_session_data(key: str, data: Any):
    """Save data to session state"""
    st.session_state[key] = data

def get_session_data(key: str, default: Any = None) -> Any:
    """Get data from session state"""
    return st.session_state.get(key, default)

def validate_input(input_value: str, input_type: str) -> tuple[bool, str]:
    """
    Validate user input
    
    Args:
        input_value: The input value to validate
        input_type: Type of input (email, phone, name, etc.)
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if input_value is None or empty
    if input_value is None:
        return False, "This field is required"
    
    # Convert to string and check if empty after stripping
    if isinstance(input_value, str):
        if not input_value.strip():
            return False, "This field is required"
        input_value = input_value.strip()
    else:
        # Handle non-string inputs
        input_value = str(input_value)
        if not input_value:
            return False, "This field is required"
    
    if input_type == 'email':
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, input_value):
            return False, "Please enter a valid email address"
    
    elif input_type == 'phone':
        if not input_value.isdigit():
            return False, "Phone number should contain only digits"
        if len(input_value) < 10:
            return False, "Phone number should be at least 10 digits"
    
    elif input_type == 'name':
        if len(input_value) < 2:
            return False, "Name should be at least 2 characters long"
        if len(input_value) > 50:
            return False, "Name should not exceed 50 characters"
    
    elif input_type == 'password':
        if len(input_value) < 6:
            return False, "Password should be at least 6 characters long"
    
    return True, ""

def format_skills_list(skills: List[str]) -> str:
    """Format skills list for display"""
    if not skills:
        return "None"
    
    if len(skills) <= 3:
        return ", ".join(skills)
    else:
        return ", ".join(skills[:3]) + f" and {len(skills) - 3} more"

def create_progress_bar(percentage: float, title: str) -> None:
    """Create a custom progress bar"""
    st.write(f"**{title}**")
    progress_color = get_progress_color(percentage)
    st.markdown(f"""
    <div style="width: 100%; background-color: #f0f0f0; border-radius: 10px; overflow: hidden;">
        <div style="width: {percentage}%; background-color: {progress_color}; height: 20px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">
            {percentage:.1f}%
        </div>
    </div>
    """, unsafe_allow_html=True)

def get_progress_color(percentage: float) -> str:
    """Get color for progress bar based on percentage"""
    if percentage >= 80:
        return "#4CAF50"  # Green
    elif percentage >= 60:
        return "#FF9800"  # Orange
    elif percentage >= 40:
        return "#FFC107"  # Yellow
    else:
        return "#F44336"  # Red

def create_skill_card(skill: str, level: str, status: str) -> None:
    """Create a skill card component"""
    status_color = {
        'existing': '#4CAF50',
        'missing': '#F44336',
        'learning': '#FF9800'
    }.get(status, '#9E9E9E')
    
    st.markdown(f"""
    <div style="border: 1px solid #ddd; border-radius: 8px; padding: 10px; margin: 5px 0; background-color: #f8f9fa;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div style="color: #333;">
                <strong style="color: #333;">{skill}</strong>
                <br><small style="color: #666;">{level}</small>
            </div>
            <div style="background-color: {status_color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px;">
                {status.title()}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def create_course_card(course: Dict) -> None:
    """Create a course card component"""
    level_colors = {
        'beginner': '#4CAF50',
        'intermediate': '#FF9800',
        'advanced': '#F44336'
    }
    
    level = course.get('level', 'intermediate').lower()
    color = level_colors.get(level, '#9E9E9E')
    
    st.markdown(f"""
    <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; margin: 10px 0; background-color: #f8f9fa;">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 10px;">
            <h4 style="margin: 0; color: #333;">{course.get('title', 'Course Title')}</h4>
            <div style="background-color: {color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px;">
                {course.get('level', 'Intermediate').title()}
            </div>
        </div>
        <p style="margin: 5px 0; color: #666; font-size: 14px;">
            <strong style="color: #333;">Provider:</strong> {course.get('provider', 'Unknown')}<br>
            <strong style="color: #333;">Duration:</strong> {course.get('duration', 'Not specified')}<br>
            <strong style="color: #333;">Skill:</strong> {course.get('skill', 'General')}
        </p>
        <a href="{course.get('link', '#')}" target="_blank" style="display: inline-block; background-color: #007bff; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px; margin-top: 10px;">
            View Course
        </a>
    </div>
    """, unsafe_allow_html=True)

def create_roadmap_phase(phase: Dict, phase_number: int, courses_for_phase: List[Dict] = None) -> None:
    """Create a roadmap phase component with integrated courses and projects"""
    # Update the title to reflect the correct phase number
    phase_title = f"Phase {phase_number}: {phase.get('difficulty', 'Not specified').title()} Skills"
    
    st.markdown(f"""
    <div style="border: 2px solid #007bff; border-radius: 12px; padding: 15px; margin: 10px 0; background-color: #f8f9fa; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
        <h3 style="color: #007bff; margin: 5px 0; font-size: 1.3rem;">{phase_title}</h3>
        <div style="background-color: #007bff; color: white; padding: 4px 12px; border-radius: 12px; font-size: 12px; display: inline-block; margin-bottom: 10px;">
            {phase.get('difficulty', 'Not specified').title()}
        </div>
    """, unsafe_allow_html=True)
    
    # Topics
    if phase.get('topics'):
        st.write("**Topics:**")
        for topic in phase['topics']:
            st.write(f"- {topic}")
            st.markdown("<div style='margin-bottom: 2px;'></div>", unsafe_allow_html=True)
    
        
        
    # Phase completion button
    if st.button(f"Mark Phase {phase_number} Complete", key=f"complete_phase_{phase_number}"):
        # Update learning streak
        if 'learning_streak' not in st.session_state:
            st.session_state.learning_streak = {
                'current_streak': 0,
                'last_active_date': None,
                'total_days': 0,
                'completed_phases': []
            }
        
        if phase_number not in st.session_state.learning_streak['completed_phases']:
            st.session_state.learning_streak['completed_phases'].append(phase_number)
            st.success(f"Phase {phase_number} marked as complete! Keep up the great work!")
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

def create_learning_streak() -> None:
    """Create a learning streak tracker"""
    # Initialize streak if not exists
    if 'learning_streak' not in st.session_state:
        st.session_state.learning_streak = {
            'current_streak': 0,
            'last_active_date': None,
            'total_days': 0,
            'completed_phases': []
        }
    
    streak_data = st.session_state.learning_streak
    
    # Check if user is active today
    from datetime import datetime, date
    today = date.today()
    
    # Update streak logic
    if streak_data['last_active_date']:
        last_active = datetime.strptime(streak_data['last_active_date'], '%Y-%m-%d').date()
        if today == last_active:
            # Already active today
            pass
        elif (today - last_active).days == 1:
            # Consecutive day
            streak_data['current_streak'] += 1
            streak_data['total_days'] += 1
        else:
            # Streak broken
            streak_data['current_streak'] = 1
            streak_data['total_days'] += 1
    else:
        # First time
        streak_data['current_streak'] = 1
        streak_data['total_days'] = 1
    
    streak_data['last_active_date'] = today.strftime('%Y-%m-%d')
    
    # Display streak
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px; border-radius: 10px; margin: 10px 0;">
        <h4 style="margin: 0; color: white;">🔥 Learning Streak</h4>
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="font-size: 20px; font-weight: bold;">{current_streak} days</div>
                <div style="font-size: 12px; opacity: 0.9;">Current Streak</div>
            </div>
            <div>
                <div style="font-size: 18px; font-weight: bold;">{total_days} days</div>
                <div style="font-size: 12px; opacity: 0.9;">Total Active Days</div>
            </div>
        </div>
    </div>
    """.format(
        current_streak=streak_data['current_streak'],
        total_days=streak_data['total_days']
    ), unsafe_allow_html=True)
    
    return streak_data

def load_css_styles() -> None:
    """Load custom CSS styles with modern typography"""
    st.markdown("""
    <style>
        /* Import modern fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Roboto:wght@300;400;500;700&family=Poppins:wght@300;400;500;600;700&display=swap');
        
        /* Global typography */
        * {
            font-family: 'Inter', 'Roboto', 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        
        /* Improved typography hierarchy */
        h1 {
            font-family: 'Inter', sans-serif !important;
            font-weight: 700 !important;
            font-size: 2.5rem !important;
            line-height: 1.2 !important;
            color: #1a202c !important;
            margin-bottom: 1rem !important;
        }
        
        h2 {
            font-family: 'Inter', sans-serif !important;
            font-weight: 600 !important;
            font-size: 1.875rem !important;
            line-height: 1.3 !important;
            color: #2d3748 !important;
            margin-top: 1.5rem !important;
            margin-bottom: 1rem !important;
        }
        
        h3 {
            font-family: 'Inter', sans-serif !important;
            font-weight: 600 !important;
            font-size: 1.5rem !important;
            line-height: 1.4 !important;
            color: #2d3748 !important;
            margin-top: 1.25rem !important;
            margin-bottom: 0.75rem !important;
        }
        
        h4 {
            font-family: 'Inter', sans-serif !important;
            font-weight: 500 !important;
            font-size: 1.25rem !important;
            line-height: 1.4 !important;
            color: #4a5568 !important;
            margin-top: 1rem !important;
            margin-bottom: 0.5rem !important;
        }
        
        p, div[data-baseweb="ui-text"] {
            font-family: 'Inter', sans-serif !important;
            font-size: 1rem !important;
            line-height: 1.6 !important;
            color: #4a5568 !important;
        }
        
        /* Modern UI components */
        .main-header {
            text-align: center;
            padding: 2rem 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 16px;
            margin-bottom: 2rem;
        }
        
        .main-header h1 {
            color: white !important;
            margin-bottom: 0.5rem !important;
        }
        
        .main-header p {
            color: rgba(255, 255, 255, 0.9) !important;
            font-size: 1.125rem !important;
        }
        
        .skill-gap-container {
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        
        .success-message {
            background: linear-gradient(135deg, #d4f1e0 0%, #b8e6d3 100%);
            border: 1px solid #9ae6b4;
            color: #22543d;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
            font-weight: 500;
        }
        
        .error-message {
            background: linear-gradient(135deg, #fed7d7 0%, #feb2b2 100%);
            border: 1px solid #fc8181;
            color: #742a2a;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
            font-weight: 500;
        }
        
        .info-message {
            background: linear-gradient(135deg, #bee3f8 0%, #90cdf4 100%);
            border: 1px solid #63b3ed;
            color: #2c5282;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
            font-weight: 500;
        }
        
        .two-column-layout {
            display: flex;
            gap: 2rem;
        }
        
        .left-column {
            flex: 1;
        }
        
        .right-column {
            flex: 1;
        }
        
        /* Modern button styling */
        .stButton > button {
            font-family: 'Inter', sans-serif !important;
            font-weight: 500 !important;
            border-radius: 8px !important;
            padding: 0.75rem 1.5rem !important;
            transition: all 0.2s ease !important;
        }
        
        .stButton > button:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
        }
        
        /* Job card styling */
        .job-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            transition: all 0.2s ease;
        }
        
        .job-card:hover {
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }
        
        .job-title {
            font-family: 'Inter', sans-serif;
            font-weight: 600;
            font-size: 1.25rem;
            color: #1a202c;
            margin-bottom: 0.5rem;
        }
        
        .company-name {
            font-family: 'Inter', sans-serif;
            font-weight: 500;
            color: #4a5568;
            margin-bottom: 0.25rem;
        }
        
        .job-location {
            font-family: 'Inter', sans-serif;
            color: #718096;
            font-size: 0.875rem;
            margin-bottom: 1rem;
        }
        
        .job-description {
            font-family: 'Inter', sans-serif;
            color: #4a5568;
            line-height: 1.6;
            margin-bottom: 1rem;
        }
        
        .job-skills {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        
        .skill-tag {
            background: linear-gradient(135deg, #edf2f7 0%, #e2e8f0 100%);
            color: #2d3748;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.875rem;
            font-weight: 500;
        }
        
        .apply-button {
            background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 8px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            text-decoration: none;
            display: inline-block;
        }
        
        .apply-button:hover {
            background: linear-gradient(135deg, #3182ce 0%, #2c5282 100%);
            transform: translateY(-1px);
        }
        
        /* Responsive design */
        @media (max-width: 768px) {
            .two-column-layout {
                flex-direction: column;
            }
            
            h1 {
                font-size: 2rem !important;
            }
            
            h2 {
                font-size: 1.5rem !important;
            }
            
            .main-header {
                padding: 1.5rem 1rem;
            }
        }
    </style>
    """, unsafe_allow_html=True)

def show_message(message: str, message_type: str = 'info') -> None:
    """Display a styled message"""
    css_classes = {
        'success': 'success-message',
        'error': 'error-message',
        'info': 'info-message'
    }
    
    css_class = css_classes.get(message_type, 'info-message')
    
    st.markdown(f"""
    <div class="{css_class}">
        {message}
    </div>
    """, unsafe_allow_html=True)

def get_timestamp() -> str:
    """Get current timestamp as string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def save_to_json_file(data: Dict, filename: str) -> bool:
    """Save data to JSON file"""
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"Error saving file: {e}")
        return False

def load_from_json_file(filename: str) -> Optional[Dict]:
    """Load data from JSON file"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

def format_time_commitment(time_str: str) -> str:
    """Format time commitment string"""
    if not time_str:
        return "Not specified"
    
    time_str = time_str.lower().strip()
    
    if 'hour' in time_str:
        return f"{time_str.title()} per week"
    elif 'month' in time_str:
        return f"Complete in {time_str.title()}"
    else:
        return time_str.title()

def create_download_button(data: Dict, filename: str, button_text: str = "Download") -> None:
    """Create a download button for JSON data"""
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    st.download_button(
        label=button_text,
        data=json_str,
        file_name=filename,
        mime='application/json'
    )

def check_openai_api_key() -> bool:
    """Check if OpenAI API key is available"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        st.error("OpenAI API key not found. Please set the OPENAI_API_KEY environment variable.")
        return False
    return True

def create_sidebar_navigation() -> str:
    """Create sidebar navigation"""
    st.sidebar.title("Navigation")
    
    if st.session_state.get('logged_in'):
        pages = {
            'dashboard': 'Dashboard',
            'input': 'Learning Path Input',
            'analysis': 'Skill Analysis',
            'roadmap': 'Learning Roadmap',
            'courses': 'Course Recommendations',
            'jobs': 'Internships & Jobs',
            'profile': 'Edit Profile'
        }
        
        # Show user info
        st.sidebar.markdown(f"**Logged in as:** {st.session_state.get('user_name', 'User')}")
        st.sidebar.markdown(f"**Email:** {st.session_state.get('user_email', 'user@example.com')}")
        
        st.sidebar.markdown("---")
        
        # Use buttons instead of selectbox for better visibility
        current_page = st.session_state.get('current_page', 'dashboard')
        
        selected_page = current_page
        for page_key, page_name in pages.items():
            if st.sidebar.button(page_name, key=f"nav_{page_key}", use_container_width=True):
                selected_page = page_key
        
        st.sidebar.markdown("---")
        
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()
        
        return selected_page
    else:
        st.sidebar.markdown("**Please login to continue**")
        return 'login'

def load_jobs_data() -> Dict:
    """Load jobs data from JSON file"""
    try:
        with open('data/jobs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"jobs": {}}
    except json.JSONDecodeError:
        return {"jobs": {}}

def create_job_card(job: Dict) -> None:
    """Create a job opportunity card with modern styling"""
    st.markdown(f"""
    <div class="job-card">
        <div class="job-title">{job['title']}</div>
        <div class="company-name">{job['company']}</div>
        <div class="job-location">{'Location: ' + job['location'] if job['location'] != 'Remote' else 'Remote'}</div>
        <div class="job-description">{job['description']}</div>
        <div class="job-skills">
    """, unsafe_allow_html=True)
    
    for skill in job['skills']:
        st.markdown(f'<span class="skill-tag">{skill}</span>', unsafe_allow_html=True)
    
    st.markdown(f"""
        </div>
        <a href="{job['apply_link']}" target="_blank" class="apply-button">Apply Now</a>
    </div>
    """, unsafe_allow_html=True)

def create_animated_spinner(message: str = "Loading...") -> None:
    """Create an animated loading spinner"""
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem;">
        <div style="font-size: 2rem; margin-bottom: 1rem;">{message}</div>
        <div style="font-size: 3rem;">Loading...</div>
    </div>
    """, unsafe_allow_html=True)
