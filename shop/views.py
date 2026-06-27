from django.http import HttpResponse
from .models import Product
from .models import Contact
from .models import Orders
import json
from .models import OrderUpdate
from django.shortcuts import render
from math import ceil

# Create your views here.
def index(request):
    # products = Product.objects.all()
    # print(products)
    # n = len(products)
    # nslides = n//4 + ceil((n/4)-(n//4))
    allProds = []
    catprods = Product.objects.values('category','id')
    cats = {item['category'] for item in catprods}
    for cat in cats:
        prod = Product.objects.filter(category=cat)
        n = len(prod)
        nslides = n//4 + ceil((n/4)-(n//4))
        allProds.append([prod,range(1, nslides),nslides])
    #params = {'no_of_slides': nslides,'range': range(1,nslides),'product': products}
    # allProds = [[products, range(1, nslides),nslides],
    #             [products, range(1, nslides),nslides]]
    params = {'allProds':allProds}
    return render(request,"shop/index.html",params)
def about(request):
    return render(request,"shop/about.html")
def contact(request):
    if request.method=="POST":
        print(request)
        name = request.POST.get("name", '')
        email = request.POST.get("email", '')
        phone = request.POST.get("phone", '')
        message = request.POST.get("message", '')
        print(name,email,phone,message)
        contact = Contact(name=name,email=email,phone=phone,message=message)
        contact.save()
    return render(request,"shop/contact.html")
def tracker(request):
    if request.method == "POST":
        orderId = request.POST.get("orderId", '')
        email = request.POST.get("email", '')
        try:
            order = Orders.objects.filter(order_id=orderId, email=email)
            if len(order)>0:
                update = OrderUpdate.objects.filter(order_id=orderId).order_by('timestamp')
                updates = []
                for item in update:
                    updates.append({'text':item.update_desc, 'time': item.timestamp})
                print(updates)
                response = json.dumps([updates, order[0].items_json], default=str)
                return HttpResponse(response)
            else:
                return HttpResponse('[]')
        except Exception as e:
            return HttpResponse(f'exception {e}')
    return render(request,"shop/tracker.html")
def search(request):
    return render(request,"shop/search.html")
def products(request, myid):
    #Fetch the product using the id
    product = Product.objects.filter(id=myid)
    print(product)
    return render(request,"shop/products.html",{"product":product[0]})
def checkout(request):
    if request.method == "POST":
        print(request)
        items_json = request.POST.get("itemsjson", '')
        name = request.POST.get("name", '')
        email = request.POST.get("email", '')
        address = request.POST.get("address1", '') + " " + request.POST.get("address2", '')
        city = request.POST.get("city", '')
        state = request.POST.get("state", '')
        zip_code = request.POST.get("zip_code", '')
        phone = request.POST.get("phone", '')
        # print(name, email, phone,address,city, state, zip_code)
        order = Orders(items_json=items_json, name=name, email=email, phone=phone, address=address, city=city, state=state, zip_code=zip_code)
        order.save()
        update = OrderUpdate(order_id=order.order_id, update_desc="The order has been placed")
        update.save()
        thank = True
        id = order.order_id
        return render(request, "shop/checkout.html", {'thank':thank, 'id':id} )
    return render(request,"shop/checkout.html")