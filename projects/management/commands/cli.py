import sys
from datetime import date, datetime
from django.core.management.base import BaseCommand
from django.contrib.auth import authenticate, get_user_model
from users.forms import CustomUserCreationForm
from projects.models import Project

CURRENT_USER = None
User = get_user_model()


def get_valid_date(prompt):
    while True:
        date_str = input(prompt).strip()
        try:
            input_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            return input_date
        except ValueError:
            print(" Invalid date format. Please use YYYY-MM-DD format.")

def cli_register():
    print("\n--- User Registration ---")
    
    email = input("Email: ").strip()
    first_name = input("First Name: ").strip()
    last_name = input("Last Name: ").strip()
    mobile_phone = input("Mobile Phone (e.g., 01xxxxxxxxx): ").strip()
    password = input("Password: ")
    confirm_password = input("Confirm Password: ")
    
    form = CustomUserCreationForm(data={
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'mobile_phone': mobile_phone,
        'password2': password,
        'confirm_password': confirm_password 
    })
    
    if form.is_valid():
        try:
            user = form.save(commit=False)
            user.set_password(password)
            user.save()
            print("\n Registration successful! You can now log in.")
        except Exception as e:
            print(f"\n An error occurred during saving: {e}")
    else:
        print("\n Registration failed due to validation errors:")
        for field, errors in form.errors.items():
            print(f"  - {field}: {', '.join(errors)}")


def cli_login():
    global CURRENT_USER
    print("\n--- User Login ---")
    
    email = input("Email: ").strip()
    password = input("Password: ")
    
    user = authenticate(username=email, password=password)
    
    if user is not None:
        if user.is_active:
            CURRENT_USER = user
            print(f"\n Login successful! Welcome, {user.first_name}.")
        else:
            print("\n Account is inactive.")
    else:
        print("\n Invalid email or password.")



def create_project():
    print("\n--- Create New Project ---")
    global CURRENT_USER
    
    title = input("Project Title: ").strip()
    details = input("Project Details: ").strip()

    while True:
        try:
            target_str = input("Total Target (EGP, e.g., 250000): ").strip()
            total_target = float(target_str)
            if total_target <= 0:
                raise ValueError
            break
        except ValueError:
            print(" Invalid target amount. Please enter a positive number.")

    start_date = get_valid_date("Start Date (YYYY-MM-DD): ")
    
    while True:
        end_date = get_valid_date("End Date (YYYY-MM-DD): ")
        
        if end_date <= start_date:
            print(" End date must be strictly after the start date.")
        elif start_date < date.today():
            print(" Start date cannot be in the past.")
        else:
            break
    
    try:
        Project.objects.create(
            owner=CURRENT_USER,
            title=title,
            details=details,
            total_target=total_target,
            start_date=start_date,
            end_date=end_date
        )
        print("\n Project created successfully!")
    except Exception as e:
        print(f"\n Failed to create project: {e}")

def view_my_projects():
    global CURRENT_USER
    if not CURRENT_USER:
        print(" Please log in to view your projects.")
        return

    my_projects = Project.objects.filter(owner=CURRENT_USER).order_by('id')
    
    if not my_projects.exists():
        print("\n You have not created any projects yet.")
        return

    print("\n--- Your Created Projects ---")
    for i, project in enumerate(my_projects):
        print(f"[{i+1}] Title: {project.title}")
        print(f"    Details: {project.details[:50]}...")
        print(f"    Target: {project.total_target} EGP")
        print(f"    Duration: {project.start_date} to {project.end_date}")
        print("-" * 20)
    
    return my_projects

def edit_my_project():
    """Allows the CURRENT_USER to edit one of their projects."""
    global CURRENT_USER
    
    my_projects = view_my_projects() 
    if not my_projects:
        return

    while True:
        try:
            choice = input("Enter the number of the project you want to edit (or 'back'): ").strip()
            if choice.lower() == 'back':
                return
            
            project_index = int(choice) - 1
            project_to_edit = my_projects[project_index]
            break
        except (ValueError, IndexError):
            print(" Invalid project number. Please try again or type 'back'.")
            continue

    print(f"\n--- Editing Project: {project_to_edit.title} ---")
    
    new_title = input(f"New Title (Current: {project_to_edit.title}) [Press Enter to skip]: ").strip()
    if new_title:
        project_to_edit.title = new_title

    new_details = input(f"New Details (Current: {project_to_edit.details[:30]}...) [Press Enter to skip]: ").strip()
    if new_details:
        project_to_edit.details = new_details

    while True:
        new_target_str = input(f"New Target (Current: {project_to_edit.total_target} EGP) [Press Enter to skip]: ").strip()
        if not new_target_str:
            break
        try:
            new_target = float(new_target_str)
            if new_target <= 0:
                raise ValueError
            project_to_edit.total_target = new_target
            break
        except ValueError:
            print(" Invalid target amount. Enter a positive number.")

    try:
        project_to_edit.save()
        print(f"\n Project '{project_to_edit.title}' updated successfully!")
    except Exception as e:
        print(f"\n Failed to update project: {e}")

def delete_my_project():
    """Allows the CURRENT_USER to delete one of their projects."""
    
    my_projects = view_my_projects() 
    if not my_projects:
        return

    while True:
        try:
            choice = input("Enter the number of the project you want to delete (or 'back'): ").strip()
            if choice.lower() == 'back':
                return
            
            project_index = int(choice) - 1
            project_to_delete = my_projects[project_index]
            break
        except (ValueError, IndexError):
            print(" Invalid project number. Please try again or type 'back'.")
            continue

    confirm = input(f" Are you sure you want to delete '{project_to_delete.title}'? (yes/no): ").lower().strip()
    
    if confirm == 'yes':
        try:
            project_to_delete.delete()
            print(f"\n Project '{project_to_delete.title}' deleted successfully!")
        except Exception as e:
            print(f"\n Failed to delete project: {e}")
    else:
        print("\nAction cancelled.")

def search_projects_by_date():
    """Allows the user to search for projects based on a date range."""
    
    print("\n--- Search Projects by Date ---")
    print("Please enter the date range (YYYY-MM-DD) you are interested in.")
    
    search_start_date = get_valid_date("Search Start Date (YYYY-MM-DD): ")
    
    search_end_date = get_valid_date("Search End Date (YYYY-MM-DD): ")
    
    if search_start_date > search_end_date:
        print("\n Error: Search Start Date cannot be after Search End Date.")
        return

    matching_projects = Project.objects.filter(
        start_date__lte=search_end_date,
        end_date__gte=search_start_date
    )

    if not matching_projects.exists():
        print(f"\n No active projects found between {search_start_date} and {search_end_date}.")
        return

    print(f"\n Found {matching_projects.count()} project(s) matching the date range:")
    print("=" * 40)
    for project in matching_projects:
        print(f"Title: {project.title}")
        print(f"  Target: {project.total_target} EGP")
        print(f"  Duration: {project.start_date} to {project.end_date}")
        print(f"  Owner: {project.owner.first_name} {project.owner.last_name}")
        print("-" * 20)
    print("=" * 40)


class Command(BaseCommand):
    help = 'Runs the Crowd-Funding Console Application.'

    def handle(self, *args, **options):
        self.main_menu()

    def main_menu(self):
        global CURRENT_USER
        while True:
            print("\n" + "="*30)
            print("CROWD-FUNDING CONSOLE APP")
            print("="*30)
            
            if CURRENT_USER:
                print(f"Welcome, {CURRENT_USER.first_name}!")
                print("1. Create Project")
                print("2. View My Projects")
                print("3. Edit My Projects")
                print("4. Delete My Projects")
                print("5. Search Projects by Date (Bonus)")
                print("6. Logout")
                print("7. Exit")
            else:
                print("1. Register")
                print("2. Login")
                print("3. Exit")
                
            choice = input("Enter your choice: ")
            
            if CURRENT_USER:
                if choice == '1':
                    create_project() 
                elif choice == '2':
                    view_my_projects() 
                elif choice == '3':
                    edit_my_project() 
                elif choice == '4':
                    delete_my_project() 
                elif choice == '5':
                    search_projects_by_date()
                elif choice == '6':
                    CURRENT_USER = None
                    print("Logged out successfully.")
                elif choice == '7':
                    print("Exiting application. Goodbye!")
                    sys.exit(0)
                else:
                    print("Invalid choice. Please try again.")
            else:
                if choice == '1':
                    cli_register()
                elif choice == '2':
                    cli_login()
                elif choice == '3':
                    print("Exiting application. Goodbye!")
                    sys.exit(0)
                else:
                    print("Invalid choice. Please try again.")