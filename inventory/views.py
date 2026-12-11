import uuid
from django.contrib.auth.decorators import login_required, user_passes_test
from decimal import Decimal
from django.http import JsonResponse
from django.db.models import Q, F
from django.shortcuts import render, redirect, get_object_or_404
from .models import (Product, StockMovement, Supplier, PurchaseOrder, PurchaseOrderItem, SupplierProduct, Sale, SaleItem, ProductReturn)
from django.db import transaction
from django.contrib.auth import authenticate, login, logout

def is_owner(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name='Owner').exists()
    )


def is_worker(user):
    return user.is_authenticated and user.groups.filter(name='Worker').exists()


def is_owner_or_worker(user):
    return is_owner(user) or is_worker(user)

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def product_list(request):

    search_query = request.GET.get('search')

    if search_query:
        products = Product.objects.filter(
            Q(product_name__icontains=search_query) |
            Q(sku__icontains=search_query) |
            Q(category__icontains=search_query)
        )
    else:
        products = Product.objects.all()

    low_stock_products = Product.objects.filter(
        quantity__gt=0,
        quantity__lte=F('minimum_stock')
    )

    out_of_stock_products = Product.objects.filter(
    quantity=0
    )

    return render(request, 'inventory/products.html', {
        'products': products,
        'search_query': search_query,
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
    })



@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def add_product(request):

    if request.method == 'POST':
        Product.objects.create(
            product_name=request.POST['product_name'],
            category=request.POST['category'],
            sku=request.POST['sku'],
            selling_price=request.POST['selling_price'],
            quantity=request.POST['quantity'],
            minimum_stock=request.POST['minimum_stock']
        )

        return redirect('product_list')

    return render(request, 'inventory/add_product.html')

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def edit_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':

        product.product_name = request.POST['product_name']
        product.category = request.POST['category']
        product.sku = request.POST['sku']
        product.selling_price = request.POST['selling_price']
        product.quantity = request.POST['quantity']
        product.minimum_stock = request.POST['minimum_stock']

        product.save()

        return redirect('product_list')

    return render(request, 'inventory/edit_product.html', {'product': product})

@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def delete_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        product.delete()

    return redirect('product_list')

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def stock_in(request):

    products = Product.objects.all()

    if request.method == 'POST':

        product_id = request.POST['product_id']
        quantity = int(request.POST['quantity'])
        if quantity <= 0:
            return render(request, 'inventory/stock_in.html', {
                'products': products,
                'error': 'Please enter a quantity greater than 0.'
            })
        reason = request.POST['reason']

        product = Product.objects.get(id=product_id)

        with transaction.atomic():

            product.quantity += quantity
            product.save()

            StockMovement.objects.create(
                product=product,
                movement_type='IN',
                quantity=quantity,
                reference_type='STOCK_IN',
                reason=reason
            )

        return redirect('product_list')

    return render(request, 'inventory/stock_in.html', {
        'products': products
    })

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def stock_history(request):

    movements = StockMovement.objects.select_related(
        'product'
    ).order_by('-created_at')

    return render(request, 'inventory/stock_history.html', {
        'movements': movements
    })

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def stock_adjust(request):

    products = Product.objects.all()

    if request.method == 'POST':

        product_id = request.POST['product_id']
        actual_quantity = int(request.POST['actual_quantity'])
        reason = request.POST['reason']

        product = get_object_or_404(Product, id=product_id)

        difference = actual_quantity - product.quantity

        if difference == 0:
            return render(request, 'inventory/stock_adjust.html', {
                'products': products,
                'error': 'No stock adjustment needed.'
            })

        with transaction.atomic():

            product.quantity = actual_quantity
            product.save()

            StockMovement.objects.create(
                product=product,
                movement_type='IN' if difference > 0 else 'OUT',
                quantity=abs(difference),
                reference_type='ADJUSTMENT',
                reason=reason
            )

        return redirect('product_list')

    return render(request, 'inventory/stock_adjust.html', {
        'products': products
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def add_supplier(request):
    if request.method == 'POST':
        Supplier.objects.create(
            supplier_name=request.POST['supplier_name'],
            contact_person=request.POST['contact_person'],
            phone=request.POST['phone'],
            email=request.POST['email'],
            address=request.POST['address']
        )
        return redirect('supplier_list')

    return render(request, 'inventory/add_supplier.html')



@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def supplier_list(request):
    search_query = request.GET.get('search')

    if search_query:
        suppliers = Supplier.objects.filter(
            Q(supplier_name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    else:
        suppliers = Supplier.objects.all()

    suppliers = suppliers.order_by('-created_at')

    return render(request, 'inventory/supplier_list.html', {
        'suppliers': suppliers,
        'search_query': search_query
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def supplier_products(request, supplier_id):

    supplier = get_object_or_404(Supplier, id=supplier_id)

    supplier_products = SupplierProduct.objects.filter(
        supplier=supplier
    ).select_related('product')

    return render(request, 'inventory/supplier_products.html', {
        'supplier': supplier,
        'supplier_products': supplier_products
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def supplier_products_json(request, supplier_id):

    supplier_products = SupplierProduct.objects.filter(
        supplier_id=supplier_id
    ).select_related('product')

    products = []

    for item in supplier_products:
        products.append({
            'id': item.product.id,
            'product_name': item.product.product_name,
            'purchase_price': str(item.purchase_price)
        })

    return JsonResponse(products, safe=False)



@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def edit_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)

    if request.method == 'POST':
        supplier.supplier_name = request.POST['supplier_name']
        supplier.contact_person = request.POST['contact_person']
        supplier.phone = request.POST['phone']
        supplier.email = request.POST['email']
        supplier.address = request.POST['address']

        supplier.save()

        return redirect('supplier_list')

    return render(request, 'inventory/edit_supplier.html', {
        'supplier': supplier
    })

@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def delete_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)

    if request.method == 'POST':
        supplier.delete()

    return redirect('supplier_list')


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def purchase_order_list(request):
    purchase_orders = PurchaseOrder.objects.select_related(
        'supplier'
    ).order_by('-created_at')

    return render(request, 'inventory/purchase_order_list.html', {
        'purchase_orders': purchase_orders
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def add_purchase_order(request):

    suppliers = Supplier.objects.all()

    if request.method == 'POST':

        order_number = request.POST['order_number']
        supplier_id = request.POST['supplier']
        order_date = request.POST['order_date']

        product_ids = request.POST.getlist('product[]')
        quantities = request.POST.getlist('quantity[]')

        # Check whether a supplier and products are selected
        if not supplier_id or not product_ids or any(not p for p in product_ids):
            return render(request, 'inventory/add_purchase_order.html', {
                'suppliers': suppliers,
                'products': Product.objects.all(),
                'error': 'Please select a supplier and at least one product.'
            })

        try:
            supplier = Supplier.objects.get(id=supplier_id)

            total_amount = Decimal('0.00')
            order_items = []

            # Validate products and get their actual supplier prices
            for i in range(len(product_ids)):

                product_id = int(product_ids[i])
                quantity = int(quantities[i])

                if quantity <= 0:
                    raise ValueError('Quantity must be greater than zero.')

                supplier_product = SupplierProduct.objects.get(
                    supplier=supplier,
                    product_id=product_id
                )

                unit_price = supplier_product.purchase_price
                subtotal = unit_price * quantity

                order_items.append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'subtotal': subtotal
                })

                total_amount += subtotal

        except Supplier.DoesNotExist:
            return render(request, 'inventory/add_purchase_order.html', {
                'suppliers': suppliers,
                'products': Product.objects.all(),
                'error': 'Invalid supplier selected.'
            })

        except SupplierProduct.DoesNotExist:
            return render(request, 'inventory/add_purchase_order.html', {
                'suppliers': suppliers,
                'products': Product.objects.all(),
                'error': 'One or more products are not assigned to this supplier.'
            })

        except (ValueError, TypeError):
            return render(request, 'inventory/add_purchase_order.html', {
                'suppliers': suppliers,
                'products': Product.objects.all(),
                'error': 'Please enter valid product quantities.'
            })

        # Save the order and its items together
        with transaction.atomic():

            purchase_order = PurchaseOrder.objects.create(
                order_number=order_number,
                supplier=supplier,
                order_date=order_date,
                total_amount=total_amount
            )

            for item in order_items:

                PurchaseOrderItem.objects.create(
                    purchase_order=purchase_order,
                    product_id=item['product_id'],
                    quantity=item['quantity'],
                    unit_price=item['unit_price'],
                    subtotal=item['subtotal']
                )

        return redirect('purchase_order_list')

    return render(request, 'inventory/add_purchase_order.html', {
        'suppliers': suppliers,
        'products': Product.objects.all()
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def assign_supplier_product(request):

    suppliers = Supplier.objects.all()
    products = Product.objects.all()

    if request.method == 'POST':

        supplier_id = request.POST['supplier']
        product_id = request.POST['product']
        purchase_price = request.POST['purchase_price']

        SupplierProduct.objects.update_or_create(
            supplier_id=supplier_id,
            product_id=product_id,
            defaults={
                'purchase_price': purchase_price
            }
        )

        return redirect('assign_supplier_product')

    return render(request, 'inventory/assign_supplier_product.html', {
        'suppliers': suppliers,
        'products': products
    })

@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def get_supplier_products(request, supplier_id):

    supplier_products = SupplierProduct.objects.filter(
        supplier_id=supplier_id
    ).select_related('product')

    products = []

    for item in supplier_products:
        products.append({
            'id': item.product.id,
            'product_name': item.product.product_name,
            'purchase_price': float(item.purchase_price)
        })

    return JsonResponse(products, safe=False)

@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def receive_purchase_order(request, order_id):

    if request.method == 'POST':

        with transaction.atomic():

            purchase_order = PurchaseOrder.objects.select_for_update().get(
                id=order_id
            )

            # Prevent receiving the same order twice
            if purchase_order.status != 'PENDING':
                return redirect('purchase_order_list')

            # Get all products in this purchase order
            order_items = PurchaseOrderItem.objects.filter(
                purchase_order=purchase_order
            )

            for item in order_items:

                # Increase product stock
                product = Product.objects.get(id=item.product_id)

                product.quantity += item.quantity
                product.save()

                # Record stock movement
                StockMovement.objects.create(
                    product_id=item.product_id,
                    movement_type='IN',
                    quantity=item.quantity,
                    reference_type='PURCHASE_ORDER',
                    reference_id=purchase_order.id,
                    reason='Purchase order received'
                )

            # Update order status
            purchase_order.status = 'RECEIVED'
            purchase_order.save()

    return redirect('purchase_order_list')

def user_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        else:
            return render(request, 'inventory/login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'inventory/login.html')

def permission_denied(request):
    return render(request, 'inventory/permission_denied.html', status=403)

def user_logout(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def dashboard(request):

    total_products = Product.objects.count()

    total_suppliers = Supplier.objects.count()

    low_stock_products = Product.objects.filter(
        quantity__gt=0,
        quantity__lte=F('minimum_stock')
    ).count()

    out_of_stock_products = Product.objects.filter(
        quantity=0
    ).count()

    recent_movements = StockMovement.objects.select_related(
        'product'
    ).order_by('-created_at')[:5]

    return render(request, 'inventory/dashboard.html', {
        'total_products': total_products,
        'total_suppliers': total_suppliers,
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'recent_movements': recent_movements
    })



@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def add_sale(request):

    products = Product.objects.all().order_by('product_name')

    if request.method == 'POST':

        customer_name = request.POST['customer_name']
        customer_phone = request.POST.get('customer_phone', '')
        product_ids = request.POST.getlist('product_ids[]')
        quantities = request.POST.getlist('quantities[]')
        payment_method = request.POST['payment_method']

        if not product_ids or len(product_ids) != len(quantities):
            return render(request, 'inventory/add_sale.html', {
                'products': products,
                'error': 'Please select at least one product.'
            })

        try:
            with transaction.atomic():

                total_amount = Decimal('0.00')
                sale_items = []

                for product_id, quantity_value in zip(product_ids, quantities):

                    quantity = int(quantity_value)

                    if quantity <= 0:
                        raise ValueError('Quantity must be greater than zero.')

                    product = Product.objects.select_for_update().get(
                        id=product_id
                    )

                    if quantity > product.quantity:
                        raise ValueError(
                            f'Insufficient stock for {product.product_name}.'
                        )

                    subtotal = product.selling_price * quantity
                    total_amount += subtotal

                    sale_items.append({
                        'product': product,
                        'quantity': quantity,
                        'subtotal': subtotal
                    })

                invoice_number = 'INV-' + uuid.uuid4().hex[:10].upper()

                sale = Sale.objects.create(
                    invoice_number=invoice_number,
                    customer_name=customer_name,
                    customer_phone=customer_phone,
                    total_amount=total_amount,
                    payment_method=payment_method
                )

                for item in sale_items:

                    SaleItem.objects.create(
                        sale=sale,
                        product=item['product'],
                        quantity=item['quantity'],
                        unit_price=item['product'].selling_price,
                        subtotal=item['subtotal']
                    )

                    item['product'].quantity -= item['quantity']

                    item['product'].save(update_fields=['quantity'])

                    StockMovement.objects.create(
                        product=item['product'],
                        movement_type='OUT',
                        quantity=item['quantity'],
                        reference_type='SALE',
                        reference_id=sale.id,
                        reason='Product sold'
                    )

        except (ValueError, Product.DoesNotExist) as error:
            return render(request, 'inventory/add_sale.html', {
                'products': products,
                'error': str(error)
            })

        return redirect('view_invoice', sale_id=sale.id)
        

    return render(request, 'inventory/add_sale.html', {
        'products': products
    })

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def view_invoice(request, sale_id):

    sale = get_object_or_404(Sale, id=sale_id)

    sale_items = SaleItem.objects.filter(
        sale=sale
    ).select_related('product')

    return render(request, 'inventory/invoice.html', {
        'sale': sale,
        'sale_items': sale_items
    })

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def sales_history(request):

    sales = Sale.objects.all().order_by('-sale_date')

    return render(request, 'inventory/sales_history.html', {
        'sales': sales
    })

@login_required(login_url='login')
@user_passes_test(is_owner_or_worker, login_url='login')
def add_product_return(request):

    sales = Sale.objects.all().order_by('-sale_date')

    selected_sale_id = request.GET.get('sale_id')
    sale_items = []

    if selected_sale_id:
        sale_items = SaleItem.objects.filter(
            sale_id=selected_sale_id
        ).select_related('product')

    if request.method == 'POST':

        sale_id = request.POST['sale']
        product_id = request.POST['product']
        quantity = int(request.POST['quantity'])
        reason = request.POST['return_reason']

        sale = get_object_or_404(Sale, id=sale_id)

        sale_item = get_object_or_404(
            SaleItem,
            sale=sale,
            product_id=product_id
        )

        previous_returns = ProductReturn.objects.filter(
            sale=sale,
            product_id=product_id
        )

        already_returned = sum(
            item.quantity for item in previous_returns
        )

        if quantity <= 0:
            return render(request, 'inventory/add_product_return.html', {
                'sales': sales,
                'sale_items': sale_items,
                'selected_sale_id': sale_id,
                'error': 'Return quantity must be greater than zero.'
            })

        if quantity > sale_item.quantity - already_returned:
            return render(request, 'inventory/add_product_return.html', {
                'sales': sales,
                'sale_items': sale_items,
                'selected_sale_id': sale_id,
                'error': 'Return quantity exceeds the purchased quantity.'
            })

        refund_amount = sale_item.unit_price * quantity

        with transaction.atomic():

            ProductReturn.objects.create(
                sale=sale,
                product=sale_item.product,
                quantity=quantity,
                return_reason=reason,
                refund_amount=refund_amount
            )

            sale_item.product.quantity += quantity
            sale_item.product.save(update_fields=['quantity'])

            StockMovement.objects.create(
                product=sale_item.product,
                movement_type='IN',
                quantity=quantity,
                reference_type='RETURN',
                reference_id=sale.id,
                reason=reason
            )

        return redirect('stock_history')

    return render(request, 'inventory/add_product_return.html', {
        'sales': sales,
        'sale_items': sale_items,
        'selected_sale_id': selected_sale_id
    })


@login_required(login_url='login')
@user_passes_test(is_owner, login_url='permission_denied')
def reports(request):

    sales = Sale.objects.all().order_by('-sale_date')

    products = Product.objects.all().order_by('product_name')

    stock_movements = StockMovement.objects.select_related(
        'product'
    ).order_by('-created_at')

    total_sales = sales.count()

    total_revenue = sum(
        sale.total_amount for sale in sales
    )

    return render(request, 'inventory/reports.html', {
        'sales': sales,
        'products': products,
        'stock_movements': stock_movements,
        'total_sales': total_sales,
        'total_revenue': total_revenue
    })
