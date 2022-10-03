from models.tools import DateModel, DateTimeModel, IdentificationNumberModel
from typing import Literal
from langchain_core.tools import tool
import pandas as pd
from datetime import datetime

def convert_datetime_format(dt_str):
    dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
    return dt.strftime("%d-%m-%Y %#H.%M")

@tool
def check_availability_by_doctor(desired_date: DateModel, doctor_name: Literal['kevin anderson', 'robert martinez', 'susan davis', 'daniel miller', 'sarah wilson', 'michael green', 'lisa brown', 'jane smith', 'emily johnson', 'john doe']):
    """Checking the database if we have availability for the specific doctor."""
    df = pd.read_csv("availability.csv")
    df['date_slot_time'] = df['date_slot'].apply(lambda x: x.split(' ')[-1])
    rows = list(df[(df['date_slot'].apply(lambda x: x.split(' ')[0]) == desired_date.date) & (df['doctor_name'] == doctor_name) & (df['is_available'] == True)]['date_slot_time'])
    if len(rows) == 0:
        return "No availability in the entire day"
    return f'Availability for {desired_date.date}\nAvailable slots: ' + ', '.join(rows)

@tool
def check_availability_by_specialization(desired_date: DateModel, specialization: Literal["general_dentist", "cosmetic_dentist", "prosthodontist", "pediatric_dentist", "emergency_dentist", "oral_surgeon", "orthodontist"]):
    """Checking the database if we have availability for the specific specialization."""
    df = pd.read_csv("availability.csv")
    df['date_slot_time'] = df['date_slot'].apply(lambda x: x.split(' ')[-1])
    rows = df[(df['date_slot'].apply(lambda x: x.split(' ')[0]) == desired_date.date) & (df['specialization'] == specialization) & (df['is_available'] == True)].groupby(['specialization', 'doctor_name'])['date_slot_time'].apply(list).reset_index(name='available_slots')
    if len(rows) == 0:
        return "No availability in the entire day"
    output = f'Availability for {desired_date.date}\n'
    for row in rows.values:
        output += row[1] + ". Available slots: \n" + ', \n'.join([str(v) for v in row[2]]) + '\n'
    return output

@tool
def cancel_appointment(date: DateTimeModel, id_number: IdentificationNumberModel, doctor_name: Literal['kevin anderson', 'robert martinez', 'susan davis', 'daniel miller', 'sarah wilson', 'michael green', 'lisa brown', 'jane smith', 'emily johnson', 'john doe']):
    """Canceling an appointment."""
    df = pd.read_csv('availability.csv')
    case = df[(df['date_slot'] == convert_datetime_format(date.date)) & (df['patient_to_attend'] == id_number.id) & (df['doctor_name'] == doctor_name)]
    if len(case) == 0:
        return "No appointment found with those specifications"
    df.loc[(df['date_slot'] == convert_datetime_format(date.date)) & (df['patient_to_attend'] == id_number.id) & (df['doctor_name'] == doctor_name), ['is_available', 'patient_to_attend']] = [True, None]
    df.to_csv('availability.csv', index=False)
    return "Successfully cancelled"

@tool
def set_appointment(desired_date: DateTimeModel, id_number: IdentificationNumberModel, doctor_name: Literal['kevin anderson', 'robert martinez', 'susan davis', 'daniel miller', 'sarah wilson', 'michael green', 'lisa brown', 'jane smith', 'emily johnson', 'john doe']):
    """Set appointment or slot with the doctor."""
    df = pd.read_csv('availability.csv')
    case = df[(df['date_slot'] == convert_datetime_format(desired_date.date)) & (df['doctor_name'] == doctor_name) & (df['is_available'] == True)]
    if len(case) == 0:
        return "No available appointments for that case"
    df.loc[(df['date_slot'] == convert_datetime_format(desired_date.date)) & (df['doctor_name'] == doctor_name) & (df['is_available'] == True), ['is_available', 'patient_to_attend']] = [False, id_number.id]
    df.to_csv('availability.csv', index=False)
    return "Successfully done"

@tool
def reschedule_appointment(old_date: DateTimeModel, new_date: DateTimeModel, id_number: IdentificationNumberModel, doctor_name: Literal['kevin anderson', 'robert martinez', 'susan davis', 'daniel miller', 'sarah wilson', 'michael green', 'lisa brown', 'jane smith', 'emily johnson', 'john doe']):
    """Rescheduling an appointment."""
    df = pd.read_csv('availability.csv')
    available = df[(df['date_slot'] == convert_datetime_format(new_date.date)) & (df['is_available'] == True) & (df['doctor_name'] == doctor_name)]
    if len(available) == 0:
        return "No available slots in the desired period"
    cancel_appointment.invoke({'date': old_date, 'id_number': id_number, 'doctor_name': doctor_name})
    set_appointment.invoke({'desired_date': new_date, 'id_number': id_number, 'doctor_name': doctor_name})
    return "Successfully rescheduled"
