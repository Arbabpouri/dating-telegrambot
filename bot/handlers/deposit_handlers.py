from telethon.events import NewMessage, StopPropagation, CallbackQuery, Raw
from telethon import types, functions
from telethon.custom import Message
from settings.database import SessionLocal, UserModel
from settings.client import client
from settings.config import COIN_PLANS
from settings.strings import successfully_payment, buy_balance, PLAN_NOT_FOUND, PAYMENT_DESCRIPTION
from buttons.text_buttons import TextButtonsString, TextButtons
from buttons.inline_buttons import InlineButtons, InlineButtonsData, InlineButtonString
from functions.filters_functions import filter_user_move



# CallbackQuery handler, select buy coin with stars plan
@client.on(event=CallbackQuery(pattern=fr"^{InlineButtonsData.BUY_COIN_WITH_STARTS.decode()}", func=filter_user_move))
async def send_invoice(event: CallbackQuery.Event) -> None:
    
    try:
        
        plan_id = event.data.decode().split('_')[-1]
        plan = COIN_PLANS.get(plan_id)
        if not plan:
            await event.answer(PLAN_NOT_FOUND, alert=True)
            return
        
        title = InlineButtonString.buy_coin_with_stars(plan[0], plan[1])

        prices = [types.LabeledPrice(label=title, amount=plan[0])]

        invoice = types.Invoice(
            currency='XTR',
            prices=prices,
            name_requested=False,
            email_requested=False,
            phone_requested=False,
            shipping_address_requested=False,
            flexible=False,
            test=False
        )

        payload = plan_id.encode()
        
        await client.send_message(
            event.chat_id,
            message=title,
            file=types.InputMediaInvoice(
                title=title,
                description=PAYMENT_DESCRIPTION,
                invoice=invoice,
                payload=payload,
                provider_data=types.DataJSON('{}'),
                start_param=payload.decode()
            ),
        )        


    except Exception as e:
        print(f"Error in deposit CallbackQuery handler: {e.__repr__()}")
    finally:
        raise StopPropagation


# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.DEPOSIT_PANEL})", func=filter_user_move))
async def deposit(event: Message) -> None:
    
    try:
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            await event.reply(buy_balance(user.balance), buttons=InlineButtons.show_buy_coin_with_stars_plans())
    
    except Exception as e:
        print(f"Error in deposit NewMessage handler: {e.__repr__()}")
    
    finally:
        raise StopPropagation


@client.on(Raw(types.UpdateBotPrecheckoutQuery))
async def payment_pre_checkout_handler(event: types.UpdateBotPrecheckoutQuery):
    if event.payload.decode('UTF-8') in COIN_PLANS.keys():
        # so we have to confirm payment
        await client(
            functions.messages.SetBotPrecheckoutResultsRequest(
                query_id=event.query_id,
                success=True,
                error=None
            )
        )
    else:
        # for example, something went wrong (whatever reason). We can tell customer about that:
        await client(
            functions.messages.SetBotPrecheckoutResultsRequest(
                query_id=event.query_id,
                success=False,
                error='Something went wrong'
            )
        )

    raise StopPropagation


# That event is handled at the end, when customer payed.
@client.on(Raw(types.UpdateNewMessage))
async def payment_received_handler(event):

    try:
        print('payment_received_handler -> 0')
        if isinstance(event.message.action, types.MessageActionPaymentSentMe):
            print('payment_received_handler -> 1')

            payment: types.MessageActionPaymentSentMe = event.message.action
            plan_id = payment.payload.decode('UTF-8')
            print('payment_received_handler -> 2')

            
            # do something after payment was received
            if plan_id in COIN_PLANS.keys():
                print('payment_received_handler -> 3')

                user_id = event.message.peer_id.user_id
                print('payment_received_handler -> 3-1')


                with SessionLocal() as session:
                    user = session.query(UserModel).filter_by(user_id=user_id).first()

                    if user:
                        print('payment_received_handler -> 4')

                        amount = COIN_PLANS[plan_id][1]
                        user.balance += amount
                        session.commit()

                        await client.send_message(user_id, successfully_payment(amount=amount), buttons=TextButtons.START_MENU)
            
            raise StopPropagation

    except Exception as e:
        print(f"error in payment_received_handler : {e}")
