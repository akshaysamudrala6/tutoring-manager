import streamlit as st
import streamlit.components.v1 as components
import database as db
from datetime import date
import invoice as inv


## helper functions

def select_student(widget_key):
    students_list = db.get_all_students()
    if not students_list:
        return None

    students_dic = {}
    for s in students_list:
        label = f"{s[1]}(Grade {s[2]})"
        students_dic[label] = s[0]

    selected_option = st.selectbox("Student:", list(students_dic.keys()), key=widget_key)
    return students_dic[selected_option]


st.title("Tutoring Manager")
t1, t2, t3, t4 = st.tabs(["Log lesson", "Students", "Invoices & Payments", "Manage"])
#######################################################################################
#Students TAB
with t2:
    add, view = st.tabs(["Add Student", "View Current Students"])
    with add:
        name = st.text_input("Name of Student:")
        grade = st.number_input("Grade: ", min_value=1, max_value=12, step=1) # represents what grade they studying
        if st.button("Save Student"):
            if name.strip() == "" or grade <= 0:
                st.error("Please enter all details")
            else:
                db.add_student(name, grade)
                st.success(f"{name} in Grade {grade} added successfully")
        
    with view:
        students = db.get_all_students()
        if students:
            table_data = []
            for idx, s in enumerate(students, start=1):
                row = {"ID": idx, "Name": s[1], "Grade": s[2]}
                table_data.append(row)
            st.dataframe(table_data, use_container_width= True, hide_index= True)
        else:
            st.info("No students yet...")
            
    
#############################################################################################
#Log lesson tab

with t1:
    students_list = db.get_all_students()
    #students_list would have an array of lists that we can make as selected options
    #now the purpose of us creating a dictionary out of this is so that we map a specific student to its student_id
    if students_list:
        students_dic = {}
        for s in students_list:
            build_key = f"{s[0]}-{s[1]}(Grade {s[2]})"
            build_val = s[0]
            students_dic[build_key] = build_val
    
        selected_option = st.selectbox("Student:", list(students_dic.keys()))

        retreive_id = students_dic[selected_option]
        # Other parameters retreival of inputs
        date_selected = st.date_input("Session date:")
        date_str = date_selected.isoformat()
        duration_input = st.number_input("Duration (hrs)", min_value=1.0, step=0.5 )
        hourly_rate = st.number_input("Rate (R)", min_value=150, step=50)


        if st.button("Log session"):
            st.success("Session logged successfully")
            db.log_lesson(retreive_id, date_str, duration_input, hourly_rate)
    else:
        st.warning("Cannot log a lesson without adding students !")
#########################################################################
#invoice & payments 

with t3:
    today = date.today()
    years = []
    for i in range(5):
        years.append(today.year - i)
    st.divider()
    with st.expander("Annual Income Summary", expanded=False):
        choice = st.selectbox("Pick the year to see the Total Income:", years, key= "inc_key")
        total = db.get_income_by_year(choice)
        st.metric("Total:", f"R{total}")
    student_id = select_student("inv_student")
    if student_id is not None:

        months = ["01", "02", "03", "04", "05", "06",
                    "07", "08", "09", "10", "11", "12"]
        col1, col2 = st.columns(2)

        with col1:
            select_year = st.selectbox("Year:", years)
        with col2:
            select_month = st.selectbox("Month:", months, index= today.month-1, key="inv_month")

        date_format = f"{select_year}-{select_month}"

        unpaid = db.get_monthly_unpaid_lessons(student_id, date_format)
        summary = db.get_monthly_invoice_total(student_id, date_format)
        if unpaid:
            previous_rows = []
            for lesson_date, hours, rate in unpaid:
                previous_rows.append({
                    "Date":lesson_date,
                    "Hours": hours,
                    "Rate(R)":rate,
                    "Subtotal (R)": hours * rate
                })
            st.dataframe(previous_rows, use_container_width=True, hide_index=True)
            st.metric("Total Unpaid Due", f"R {summary[1]:,.2f}")

            if st.button("Generate PDF Invoice"):
                path = inv.generate_monthly_invoice(student_id, date_format)
                st.session_state["pdf_data"] = (student_id, date_format, path)

                saved = st.session_state.get("pdf_data")
                if saved and saved[0] == student_id and saved[1] == date_format and saved[2]:
                    with open(saved[2], "rb") as pdf_file:
                        st.download_button(
                            label="Download PDF Invoice",
                            data=pdf_file,
                            file_name=saved[2],
                            mime="application/pdf"
                        )

            if st.button("Mark Month Paid"):
                db.mark_month_paid(student_id, date_format)
                st.session_state.pop("pdf_data", None)
                st.rerun()
        else:
                st.info(f"No unpaid lessons for {date_format}")
    else:
        st.warning("Add a student first")


with t4:
    del_lessons, del_student = st.tabs(["Delete Monthly Lessons", "Remove Student"])

    with del_lessons:
        student_id = select_student("del_student")
        #the select student provides the functionality to choose the student of choice
        if student_id is not None:
            col1, col2 = st.columns(2)
            today = date.today()
            year = today.year
            years = []
            for i in range(5):
                years.append(year - i)
            months = ["01", "02", "03", "04", "05", "06",
                        "07", "08", "09", "10", "11", "12"]
            with col1:
                select_year = st.selectbox("Year:", years, key="del_year")
            with col2:
                select_month = st.selectbox("Month:", months, key="del_month", index=today.month-1)
            date_format = f"{select_year}-{select_month}"

            st.warning("Please note that pressing delete will permanantely wipe the records")
            confirm = st.checkbox("I confirm that I want to delete these records.")

            if st.button("Delete records", type="primary", disabled= not confirm):
                db.delete_monthly_lessons(student_id, date_format)
                st.session_state.pop("pdf_data", None)
                st.toast("Records permanantly wiped from memory.")
                st.rerun()
        else:
            st.warning("Add a student first")
    with del_student:
        remove_id = select_student("remove_student")
        if remove_id is not None:
            st.warning("Removing the student permanantly from the database")
            confirm = st.checkbox("I confirm I want to delete the student permanantly.")

            if st.button("Delete student", type="primary", disabled= not confirm):
                db.delete_student(remove_id)
                st.session_state.pop("pdf_data", None)
                st.toast("Student permanantly removed.")
                st.rerun()
        else:
            st.warning("No students to delete.")



##########################################################################

