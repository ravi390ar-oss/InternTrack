import database
from datetime import datetime
def display_applications(records):
    if records:
        print("""==============================================================================================================
                            INTERNTRACK Applications
==============================================================================================================""")
        print(f"{'Application_id':<15} {'Company':<15} {'Job Role':<20} {'Date':<15} {'Status':<15} {'Stipend':<15} {'Location':<15}")
        print('======================================================='*2)
        for row in records:
            location = row[5]
            if location is None:
                location = "N/A"
            stipend = row[6]
            if stipend is None:
                stipend = "N/A"
                    
            print(f'{row[1]:<15} {row[0]:<15} {row[2]:<20} {row[3]:<15} {row[4]:<15}  {stipend:<15} {location:<15}')
        print('======================================================'*2)
    else:
        print("No applications found.")


def collect_application_details():
    while True:
        company_name = input("Enter Company Name : ").strip()
        if company_name == "":
            print("invalid company name")
        else:
            break

    while True:
        job_role = input("Enter Job role : ").strip()
        if job_role == "":
            print("Invalid Job role")
        else:
            break

    while True:
        application_date = input("Enter the date(yyyy-mm-dd) : ").strip()
        try:
            datetime.strptime(application_date,"%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date")

    statuses = ["Applied", "Assessment", "Interview","Selected", "Rejected", "Withdrawn"]
    while True:
        status = input("Enter the Status : ").strip().capitalize()
        if status in statuses:
            break
        else:
            print("Invalid Status")

    website = input("Enter website(optional) : ").strip()
    if website == "":
        website = None
    location = input("Enter Location(optional) : ").strip()
    if location == "":
        location = None
    
    while True:
        stipend = input("Enter Stipend(optional) : ")
        if stipend == "":
            stipend = None
            break 
        else:   
            try:
                stipend = int(stipend)
                if stipend >= 0:
                    break
                else:
                    print("Enter Positive number")
            except ValueError:
                print("Enter valid numbers")
    
    
    return company_name, job_role, application_date, status, website, location, stipend


choice=0
while choice != 8:
        print("""===================================
            INTERNTRACK
    Internship Application Manager
===================================

    1. Add Application
    2. View All Applications
    3. Search Applications
    4. Update Application Status
    5. Withdraw Application
    6. Filter Applications
    7. Dashboard
    8. Exit""")
        try:
            choice = int(input("Enter your choice : "))
        except ValueError:
            print("Please Enter the valid choice")
            continue
        
        
        if choice == 1:
            app = collect_application_details()

            result = database.add_application(*app)

            if result == "duplicate":
                print("\nWARNING: Similar application already exists!")
                confirm = input("Do you want to add it anyway? (yes/no): ").strip().lower()

                if confirm == "yes":
                    result = database.add_application(*app, allow_duplicate=True)

                    if result == "success":
                        print("Application added successfully!")
                else:
                    print("Application cancelled.")

            elif result == "success":
                print("Application added successfully!")
                
        #View all applications
        elif choice == 2:
            view_apps = database.view_all_applications()
            display_applications(view_apps)
        
        
        elif choice == 3:
            while True:
                search_term = input("Enter Job Role to Search: ").strip()
                if search_term == "":
                    print("Please enter a job role to search.")
                else:
                    break
            search_results = database.search_application(search_term)
            if search_results:
                print('-------------------------------------')
                print(f'{"COMPANY":<15} {"JOB ROLE":<15}')
                print('-------------------------------------')
                for row in search_results:
                    print(f'{row[0]:<15} {row[1]:<15}')
                
            else:
                print("No matching applications found.")
        
        
        elif choice == 4:
            statuses = ["Applied", "Assessment", "Interview","Selected", "Rejected", "Withdrawn"]
            while True:
                try:
                    application_id = int(input("Enter application_id: "))
                    if application_id > 0:
                        break
                    else:
                        print("Enter Valid Application_ID")
                except ValueError:
                    print("Invalid Application")
            check = database.status_check(application_id)

            if check is None:
                print("Application not found")
            else:
                while True:
                    new_status = input("Enter the Status: ").strip().capitalize()
                    if new_status in statuses:
                        rows_affected = database.update_application_status(application_id, new_status)
                        if rows_affected == 1:
                    
                            print("Application updated successfully")
                            break
                        else:
                            print("Application not found")
                    else:
                        print("Invalid status. Please try again.")
            
        
        
        elif choice == 5:
            while True:
                try:
                    application_id = int(input("Enter application_id: "))
                    if application_id > 0:
                        break
                    else:
                        print("Enter Valid Application_ID")
                except ValueError:
                    print("Invalid Application")
            new_status = "Withdrawn"
            check = database.status_check(application_id)
            if check is None:
                print("Application not found.")
            elif check[0] == "Withdrawn":
                print("Already withdrawn")
            else:
                r = database.update_application_status(application_id, new_status)
                if r == 1:
                    print("Application updated successfully")
                else:
                    print("Not updated")
                
                
        
        
        elif choice == 6:
            while True:
                try:
                    filter_choice = int(input('1.Filter by Status / 2.Filter by Company / 3.Filter by Job Role : '))
                    if filter_choice in (1,2,3):
                        break
                    else:
                        print("Enter Valid filter option")
                except ValueError:
                    print("Invalid filter option")
            if filter_choice == 1 :
                status = input("Enter status to filter : ").strip().capitalize()
                res = database.filter_status(status)
                display_applications(res)
                    
            elif filter_choice == 2:
                company = input("Enter company name to filter : ").strip()
                com = database.filter_by_company(company)
                display_applications(com)

            elif filter_choice == 3:
                job_role = input("Enter Job Role to filter : ").strip()
                role = database.filter_by_role(job_role)
                display_applications(role)

       
        elif choice == 7:
            total_app = database.total_applications()
            print("""==============================================================================================================
                                    WELCOME TO DASHBOARD
==============================================================================================================""") 
            print(f"TOTAL APPLICATIONS : {total_app[0]}")
            company = database.view_dashboard_by_company()
            if company:
                print('--------------------------------------')
                print(f'{"COMPANY":<15} {"APPLICATIONS COUNT":<15}')
                print('--------------------------------------')
                for row in company:
                    print(f"{row[0]:<15} {row[1]:<15}")
            else:
                print("No company statistics available.")
            status = database.view_dashboard()
            if status:
                print('-------------------------------------')
                print(f'{"STATUS":<15} {"APPLICATIONS COUNT":<15}')
                print('-------------------------------------')
                for row in status:
                    print(f"{row[0]:<15} {row[1]:<15}")
            else:
                print("No Status statistics available.")

        elif choice == 8:
            print("Exit")
       
        else:
            print("Enter choice in the menu")




