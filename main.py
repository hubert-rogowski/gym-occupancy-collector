import os
import json
import datetime
import holidays
import pandas as pd
import csv

from dotenv import load_dotenv
load_dotenv()

from bot import Bot
from open_weather import Weather

MODE='PROD'#TEST/PROD

CURRENT_WEATHER_FILENAME=os.getenv("CURRENT_WEATHER_FILENAME")
REPORT_PATH=os.getenv("REPORT_PATH")
ERROR_LOGS_PATH=os.getenv("ERROR_LOGS_PATH")

URL=os.getenv("URL")
PASSWORD=os.getenv("PASSWORD")
LOGIN=os.getenv("LOGIN")

WEATHER_API_LAT=os.getenv("WEATHER_API_LAT")
WEATHER_API_LON=os.getenv("WEATHER_API_LON")
WEATHER_API_ENDPOINT=os.getenv("WEATHER_API_ENDPOINT")
WEATHER_API_KEY=os.getenv("WEATHER_API_KEY")

SCHOOL_START_DATE_STR=os.getenv("SCHOOL_START_DATE_STR")
SCHOOL_END_DATE_STR=os.getenv("SCHOOL_END_DATE_STR")
ACADEMIC_START_DATE=os.getenv("ACADEMIC_START_DATE")
ACADEMIC_END_DATE=os.getenv("ACADEMIC_END_DATE")
SEASONS=os.getenv("SEASONS")
TEST_MEMBERS=os.getenv("TEST_MEMBERS")

def get_current_members(mode):
    """
    mode - TEST (Load data from .env) PROD (Run the bot)
    """
    if mode=='TEST':
        return TEST_MEMBERS
    else:
        gym_bot=Bot(URL)
        try:
            gym_bot.load_gym_website()
            gym_bot.select_login_button()
            gym_bot.gym_login(LOGIN,PASSWORD)
            members=gym_bot.check_how_many_members()
            return members
        except Exception as e:
            raise Exception(f"Bot exception; Details: {e}")
        finally:
            gym_bot.close_driver()
            
def get_current_weather():
    try:
        weather_api=Weather(WEATHER_API_ENDPOINT,WEATHER_API_KEY,WEATHER_API_LON,WEATHER_API_LAT)
        weather_data=weather_api.get_weather_data()
        weather_simplified=simplify_current_weather(weather_data)
        return weather_simplified
    except Exception as e:
            raise Exception(f"OpenWeatherAPI exception; Details: {e}")
    #json_str = json.dumps(weather_simplified, indent=4)
    #with open(CURRENT_WEATHER_FILENAME, "w") as f:
    #    f.write(json_str)
def simplify_current_weather(current_weather_data):
    weather_simplified={}
    weather_simplified["weather_id"]=current_weather_data['weather'][0]['id']
    weather_simplified["weather_main"]=current_weather_data['weather'][0]['main']
    weather_simplified["feels_like"]=round(float(current_weather_data['main']['feels_like'])-273.15,2)
    weather_simplified["temp"]=round(float(current_weather_data['main']['temp'])-273.15,2)
    weather_simplified["pressure"]=current_weather_data['main']['pressure']
    weather_simplified["humidity"]=current_weather_data['main']['humidity']
    weather_simplified["wind_speed"]=current_weather_data['wind']['speed']
    weather_simplified["weather_time"]=current_weather_data['dt']
    weather_simplified["sunrise"]=current_weather_data['sys']['sunrise']
    weather_simplified["sunset"]=current_weather_data['sys']['sunset']
    weather_simplified["is_day"]=weather_simplified["sunrise"]<weather_simplified["weather_time"]<weather_simplified["sunset"]

    return weather_simplified
def fill_date_data():
    today_date_details={}
    today=datetime.date.today()
    now = datetime.datetime.now()

    holidays_poland=holidays.Poland()
    is_holiday=today in holidays_poland

    week_day=today.weekday()
    is_weekend=week_day>4

    month=today.month

    current_season=None
    season_object=json.loads(SEASONS)
    seasons=season_object.keys()
    for season in seasons:
        if month in season_object[season]:
            current_season = season

    school_end_date=datetime.datetime.strptime(SCHOOL_END_DATE_STR, "%Y-%m-%d").date()
    school_start_date=datetime.datetime.strptime(SCHOOL_START_DATE_STR, "%Y-%m-%d").date()
    is_school_holiday=school_end_date<today<school_start_date

    academic_end_date=datetime.datetime.strptime(ACADEMIC_END_DATE, "%Y-%m-%d").date()
    academic_start_date=datetime.datetime.strptime(ACADEMIC_START_DATE, "%Y-%m-%d").date()
    is_academic_holiday=academic_end_date<today<academic_start_date

    today_date_details["date"]=str(today)
    today_date_details["hour"]=now.hour
    today_date_details["week_day"]=week_day
    today_date_details["month"]=month
    today_date_details["season"]=current_season
    today_date_details["holiday"]=is_holiday
    today_date_details["weekend"]=is_weekend
    today_date_details["school_holiday"]=is_school_holiday
    today_date_details["academic_holiday"]=is_academic_holiday

    #print(f"Today is: {str(today)}")
    return today_date_details
if __name__ == '__main__':
    try:
        today_date_details=fill_date_data()
        members=int(get_current_members(MODE))
        weather_data=get_current_weather()

        #prepare main dataframes
        current_date=pd.DataFrame([today_date_details])
        current_members=pd.DataFrame({'Members':[members]})
        current_weather=pd.DataFrame([weather_data])
        final_report=pd.concat([current_date,current_members,current_weather],axis=1)
        #prepare_output_file_name
        today=datetime.date.today()
        month=today.month
        year=today.year
        file_replace=f"{month}_{year}"
        report_correct_path=REPORT_PATH.replace("@date@",file_replace)
        #check folder for the report
        reports_folder_name = os.path.dirname(report_correct_path)
        os.makedirs(reports_folder_name, exist_ok=True)
        #save report
        final_report.to_csv(
            report_correct_path,
            mode="a",  # 'a' means append
            header=not os.path.exists(
                report_correct_path
            ),
            index=False,
        )
    except Exception as e:
        #prepare_output_file_name
        today=datetime.date.today()
        month=today.month
        year=today.year
        file_replace=f"{month}_{year}"

        report_correct_path=ERROR_LOGS_PATH.replace("@date@",file_replace)
        print(report_correct_path)
        #check folder for the errors
        error_folder_name = os.path.dirname(report_correct_path)
        os.makedirs(error_folder_name, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")  

        error_message = str(e).replace("\n", " ").replace("\r", " ")
        show_header = not os.path.exists(report_correct_path)

        with open(report_correct_path, mode="a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if show_header:
                writer.writerow(["Date_time", "Error"])
            writer.writerow([timestamp, error_message])