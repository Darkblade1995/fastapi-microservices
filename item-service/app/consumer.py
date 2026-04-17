import aio_pika
import asyncio
import os
import json
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Item

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://admin:karoll123@127.0.0.1:5672/")

async def handle_user_deleted(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body)
        user_id = data.get("user_id")
        db: Session = SessionLocal()
        try:
            db.query(Item).filter(Item.id == user_id).update({"is_active": False})
            db.commit()
            print(f"Items del usuario {user_id} desactivados")
        finally:
            db.close()

async def start_consumer():
    while True:
        try:
            connection = await aio_pika.connect_robust(RABBITMQ_URL)
            channel = await connection.channel()
            queue = await channel.declare_queue("user.deleted", durable=True)
            await queue.consume(handle_user_deleted)
            print("Consumer escuchando cola user.deleted...")
            await asyncio.Future()
        except Exception as e:
            print(f"Error conectando a RabbitMQ: {e}. Reintentando en 5 segundos...")
            await asyncio.sleep(5)