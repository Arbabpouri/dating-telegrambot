from hashids import Hashids
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message, Button
from buttons.inline_buttons import InlineButtonsData
from buttons.text_buttons import TextButtons, TextButtonsString
from buttons.commands import Commands
from settings.client import client
from settings.database import SessionLocal
from settings.config import GIRL_DEFAULT_PROFILE, BOY_DEFAULT_PROFILE
from functions.check_user import check_user
from functions.filters_functions import filter_get_gender, filter_get_age, filter_get_province, filter_get_city, filter_get_name
from functions.step_functions import set_step, delete_step, Parts
from models import UserModel, Genders, ProvinceModel, CityModel
from settings.strings import (
    START_MENU, 
    GET_AGE, 
    PLEASE_SEND_AGE,
    AGE_GETED, 
    GET_PROVINCE,
    PROVINCE_NOT_FOUND,
    PROVINCE_GETED,
    GET_CITY,
    CITY_NOT_FOUND,
    GET_NAME,
    YOU_ARE_OLD, 
    YOU_ARE_CHILD,
    CITY_NOT_FOUND_IN_YOUR_PROVINCE,
    NAME_IS_LONG,
    WELCOME,
    SING_UP_SUCCSESS,
    gender_geted, 
    send_anonymous_message
)


# CallbackQuery handler, check users in callbackquery handlers
@client.on(event=CallbackQuery(func=lambda event: event.is_private))
async def check_user_inline(event: CallbackQuery.Event) -> None:
    
    invited_by = None
    data = str(event.data.decode())

    if data.startswith(str(InlineButtonsData.JOINED_IN_CHANNEL.decode())):
        
        await event.delete()
        invited_by = data.split("_")[-1]
        invited_by = int(invited_by) if invited_by.isnumeric() else None
    
    if not await check_user(event, invited_by):
        raise StopPropagation
    
    if data.startswith(str(InlineButtonsData.JOINED_IN_CHANNEL.decode())):
        await event.respond(START_MENU, buttons=TextButtons.START_MENU)
        raise StopPropagation       


@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.START} [a-zA-Z0-9]*", incoming=True, func=lambda event: event.is_private))
async def anoneymous_chat_check(event: Message) -> None:
    try:

        try:
            await check_user(event, send_message_for_join=False)
        except Exception:
            pass

        text = str(event.message.message)
        start_code = text.split(" ")[-1]
        
        with SessionLocal() as session:
            message_to_user = session.query(UserModel).filter_by(anonymous_code=start_code).first()
        
            if message_to_user and message_to_user.user_id != event.sender_id:
                
                await set_step(event.sender_id, step=Parts.ANONYMOUSE_CHAT, anonymous_code=message_to_user.anonymous_code)
                await event.respond(send_anonymous_message(message_to_user.name), buttons=TextButtons.CANCEL_USER)
                raise StopPropagation

    except StopPropagation:
        raise StopPropagation

    except Exception as e:
        print(e)


# NewMessage handler, get user gender
@client.on(event=NewMessage(pattern=rf"({TextButtonsString.IM_BOY})|({TextButtonsString.IM_GIRL})", incoming=True, func=filter_get_gender))
async def get_gender(event: Message) -> None:
    try:
        
        is_boy = True if str(event.message.message) == TextButtonsString.IM_BOY else False
        
        with SessionLocal() as session:
        
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.gender = Genders.MALE if is_boy else Genders.FEMALE
            user.profile_address = BOY_DEFAULT_PROFILE if is_boy else GIRL_DEFAULT_PROFILE
            
            session.commit()
        
        await event.reply(gender_geted(is_boy=is_boy))
        await event.respond(GET_AGE, buttons=TextButtons.ages())
        await set_step(event.sender_id, Parts.GET_AGE)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


# NewMessage handler, get_age
@client.on(event=NewMessage(pattern=r"[0-9]*", incoming=True, func=filter_get_age))
async def get_age(event: Message) -> None:
    try:
        
        age = str(event.message.message)

        if not age.isnumeric():
            await event.reply(PLEASE_SEND_AGE, buttons=TextButtons.ages())
            return
        
        age = int(age)
        
        if age < 13:
            await event.reply(YOU_ARE_CHILD, buttons=TextButtons.ages())
            return
        elif age > 65:
            await event.reply(YOU_ARE_OLD, buttons=TextButtons.ages())
            return
        
        with SessionLocal() as session:
        
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.age = age
            provinces = session.query(ProvinceModel).all()
            
            
            session.commit()

            await event.reply(AGE_GETED)
            await event.respond(GET_PROVINCE, buttons=TextButtons.provinces_or_citys_items(provinces))
            await set_step(event.sender_id, Parts.GET_PROVINCE)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


# NewMessage handler, get province
@client.on(event=NewMessage(pattern=r".*", incoming=True, func=filter_get_province))
async def get_province(event: Message) -> None:
    try:
        
        province_name = str(event.message.message)
        
        with SessionLocal() as session:
            
            province_query = session.query(ProvinceModel)
            province = province_query.filter_by(name=province_name).first()
            
            if not province:
                provinces = province_query.all()
                await event.reply(PROVINCE_NOT_FOUND, buttons=TextButtons.provinces_or_citys_items(provinces))
                return
        
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.province = province
            
            session.commit()
        
            await event.reply(PROVINCE_GETED)
            await event.respond(GET_CITY, buttons=TextButtons.provinces_or_citys_items(province.citys))
            await set_step(event.sender_id, Parts.GET_CITY)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


# NewMessage handler, get city
@client.on(event=NewMessage(pattern=r".*", incoming=True, func=filter_get_city))
async def get_city(event: Message) -> None:
    try:
        
        city_name = str(event.message.message)
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            city_query = session.query(CityModel)
            city = city_query.filter_by(name=city_name).first()
            
            if not city:
                await event.reply(CITY_NOT_FOUND, buttons=TextButtons.provinces_or_citys_items(user.province.citys))
                return
            
            if user.province.name != city.province.name:
                await event.reply(CITY_NOT_FOUND_IN_YOUR_PROVINCE, buttons=TextButtons.provinces_or_citys_items(user.province.citys))
                return
            
            user.city = city
            user.gps_x = city.gps_x
            user.gps_y = city.gps_y
            
            session.commit()
        
            await event.respond(GET_NAME, buttons=Button.clear(), parse_mode='html')
            await set_step(event.sender_id, Parts.GET_NAME)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation
    

# NewMessage handler, get name
@client.on(event=NewMessage(pattern=r".*", incoming=True, func=filter_get_name))
async def get_name(event: Message) -> None:
    try:
        
        name = str(event.message.message)
        
        if len(name) > 30:
            await event.reply(NAME_IS_LONG)
            return
        
        with SessionLocal() as session:
        
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            user.name = name
            
            session.commit()
        
            await event.reply(SING_UP_SUCCSESS)
            await event.respond(WELCOME, buttons=TextButtons.START_MENU)
            await delete_step(event.sender_id)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


# NewMessage handler, show send message panel
@client.on(event=NewMessage(pattern=r".*", incoming=True, func=lambda event: event.is_private))
async def check_user_text(event: Message) -> None:

    invited_by = None
    text = str(event.message.message)

    if text.lower().startswith(f"{Commands.START.lower()} "):
        
        start_code = text.split(" ")[-1]
        
        hashid = Hashids()
        invited_by = int(hashid.decode(start_code)[0]) if start_code and int(hashid.decode(start_code)[0]) != event.sender_id else None

        if not await check_user(event, invited_by):

            raise StopPropagation
    
    elif text.lower().startswith(Commands.START.lower()):
        
        if not await check_user(event, invited_by):

            raise StopPropagation
        
        await delete_step(event.sender_id)
        await event.respond(START_MENU, buttons=TextButtons.START_MENU)
        raise StopPropagation
