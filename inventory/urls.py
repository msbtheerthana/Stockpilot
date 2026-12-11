
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-sale/', views.add_sale, name='add_sale'),
    path('invoice/<int:sale_id>/', views.view_invoice, name='view_invoice'),
    path('sales-history/', views.sales_history, name='sales_history'),
    path('add-product-return/', views.add_product_return, name='add_product_return'),
    path('logout/', views.user_logout, name='logout'),
    path('permission-denied/', views.permission_denied, name='permission_denied'),
    path('products/', views.product_list, name='product_list'),
    path('add-product/', views.add_product, name='add_product'),
    path('edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('stock-in/', views.stock_in, name='stock_in'),
    path('stock-history/', views.stock_history, name='stock_history'),
    path('stock-adjust/', views.stock_adjust, name='stock_adjust'),
    path('add-supplier/', views.add_supplier, name='add_supplier'),
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('edit-supplier/<int:supplier_id>/', views.edit_supplier, name='edit_supplier'),
    path('delete-supplier/<int:supplier_id>/', views.delete_supplier, name='delete_supplier'),
    path('supplier-products/<int:supplier_id>/', views.supplier_products, name='supplier_products'),
    path(
    'supplier-products-data/<int:supplier_id>/',
    views.supplier_products_json,
    name='supplier_products_json'
    ),
    path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),
    path(
    'receive-purchase-order/<int:order_id>/',
    views.receive_purchase_order,
    name='receive_purchase_order'
    ),
    path('add-purchase-order/', views.add_purchase_order, name='add_purchase_order'),
    path(
    'assign-supplier-product/',
    views.assign_supplier_product,
    name='assign_supplier_product'
    ),
    path(
    'supplier-products/<int:supplier_id>/',
    views.get_supplier_products,
    name='get_supplier_products'
    ),
    path('reports/', views.reports, name='reports'),
]
