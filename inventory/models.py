
from django.db import models


class Product(models.Model):
    id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, null=True, blank=True)
    sku = models.CharField(max_length=30, unique=True)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=0)
    minimum_stock = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'products'
        managed = False


class StockMovement(models.Model):
    id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.DO_NOTHING,
        db_column='product_id'
    )
    movement_type = models.CharField(max_length=3)
    quantity = models.IntegerField()
    reference_type = models.CharField(max_length=30, null=True, blank=True)
    reference_id = models.IntegerField(null=True, blank=True)
    reason = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movements'
        managed = False



class Supplier(models.Model):
    id = models.AutoField(primary_key=True)
    supplier_name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    email = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'suppliers'
        managed = False


class PurchaseOrder(models.Model):
    id = models.AutoField(primary_key=True)
    order_number = models.CharField(max_length=30, unique=True)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.DO_NOTHING,
        db_column='supplier_id'
    )
    order_date = models.DateField()
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    status = models.CharField(max_length=20, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'purchase_orders'
        managed = False


class PurchaseOrderItem(models.Model):
    id = models.AutoField(primary_key=True)
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.DO_NOTHING,
        db_column='purchase_order_id'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.DO_NOTHING,
        db_column='product_id'
    )
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'purchase_order_items'
        managed = False


class SupplierProduct(models.Model):
    id = models.AutoField(primary_key=True)

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.DO_NOTHING,
        db_column='supplier_id'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.DO_NOTHING,
        db_column='product_id'
    )

    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    class Meta:
        db_table = 'supplier_products'
        managed = False


class Sale(models.Model):
    id = models.AutoField(primary_key=True)
    invoice_number = models.CharField(max_length=30, unique=True)
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=15, null=True, blank=True)
    sale_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sales'
        managed = False


class SaleItem(models.Model):
    id = models.AutoField(primary_key=True)
    sale = models.ForeignKey(
        Sale,
        on_delete=models.DO_NOTHING,
        db_column='sale_id'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.DO_NOTHING,
        db_column='product_id'
    )
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'sale_items'
        managed = False


class ProductReturn(models.Model):
    id = models.AutoField(primary_key=True)

    sale = models.ForeignKey(
        Sale,
        on_delete=models.DO_NOTHING,
        db_column='sale_id'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.DO_NOTHING,
        db_column='product_id'
    )

    quantity = models.IntegerField()
    return_reason = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )
    refund_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    return_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_returns'
        managed = False