from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis_om import get_redis_connection, HashModel
from starlette.requests import Request
import requests
import time
from fastapi.background import BackgroundTasks

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins = ['http://localhost:3000'],
    allow_methods = ['*'],
    allow_headers = ['*']
)

# different database for now in same db as free tier allows one at a time will change in next iteration
redis = get_redis_connection(
    host = "redis-17181.c301.ap-south-1-1.ec2.cloud.redislabs.com",
    port = 17181,
    password = "3nN5MzRvQgl06Ojqryjj0Nmr5i6YyBhe",
    decode_responses = True
)

class Order(HashModel, index=True):
    product_id : str
    price: float
    fee : float
    total: float 
    quantity: int
    status : str # pending, completed, refunded

    class Meta:
        database = redis

@app.get("/orders/{pk}")
def get(pk: str):
    return Order.get(pk)


@app.post('/orders')
async def create(request: Request, background_tasks: BackgroundTasks): # id , quantity
    body = await request.json()

    req = requests.get('http://localhost:8000/products/%s' % body['id'])
    product = req.json()

    order = Order(
        product_id = body['id'],
        price= product['price'],
        fee =0.2 * product['price'],
        total = 1.2 * product['price'],
        quantity = body['quantity'],
        status = 'pending'

    )
    order.save()

    background_tasks.add_task(order_completed, order)
    return order

    order_completed(order)

    return order

def order_completed(order: Order):
    time.sleep(5) 
    order.status = 'completed'
    order.save()

    
