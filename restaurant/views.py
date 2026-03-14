from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render
from django.db.models import Q
import json
from datetime import timedelta
from collections import defaultdict
from .models import Orders 
from .utils import build_base_context, role_required  # if you keep utils like before



from .models import (
    Category,
    MenuItem,
    EmployeeProfile,
    RestaurantTable,
    Orders,
    OrderItem,
)



# ---------- Helper: get current user's role ----------

def get_role(user):
    """
    Return current user's role string (WAITER/KITCHEN/CASHIER/MANAGER) or None.
    """
    try:
        return user.employee_profile.role
    except (EmployeeProfile.DoesNotExist, AttributeError):
        return None


def build_base_context(request):
    """
    Common context for header/navbar:
    - user_role
    - can_see_tables, can_see_new_order, can_see_orders, can_see_kitchen, can_see_admin, can_see_dashboard
    """
    is_auth = request.user.is_authenticated
    is_super = is_auth and request.user.is_superuser
    role = get_role(request.user) if is_auth else None

    def can(*roles):
        if not is_auth:
            return False
        if is_super:
            return True
        return role in roles

    context = {
        "user_role": role,
        "is_superuser": is_super,
        "can_see_tables": can("WAITER", "MANAGER", "CASHIER"),
        "can_see_new_order": can("WAITER", "MANAGER"),
        "can_see_orders": can("WAITER", "KITCHEN", "CASHIER", "MANAGER"),
        "can_see_kitchen": can("KITCHEN", "MANAGER"),
        "can_see_admin": is_super or can("MANAGER",),
        "can_see_dashboard": can("MANAGER",),   # 👈 only Manager (+ superuser via can())
    }
    return context


# ---------- Decorator: role required (security) ----------

def role_required(allowed_roles):
    """
    Use with @login_required.
    Example:
        @login_required(login_url='login')
        @role_required(['WAITER', 'MANAGER'])
        def some_view(...):
            ...
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            # superuser always allowed
            if request.user.is_authenticated and request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            role = get_role(request.user)
            if role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You do not have permission to access this page.")
            return redirect("home")
        return wrapper
    return decorator


# ---------- Auth views ----------

def signup_view(request):
    ctx = build_base_context(request)

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        mobile = request.POST.get("mobile", "").strip()
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        error = None

        # basic validations
        if not all([full_name, username, email, mobile, password1, password2]):
            error = "All fields are required."
        elif password1 != password2:
            error = "Passwords do not match."
        elif User.objects.filter(username__iexact=username).exists():
            error = "This username is already taken. Please choose another one."
        elif User.objects.filter(email__iexact=email).exists():
            error = "An account with this email already exists."
        elif EmployeeProfile.objects.filter(phone=mobile).exists():
            error = "This mobile number is already registered."

        if error:
            ctx.update({
                "error": error,
                "full_name": full_name,
                "username_value": username,
                "email_value": email,
                "mobile_value": mobile,
            })
            return render(request, "signup.html", ctx)

        # create Django user (username is display name)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
        )
        
        # create employee profile with full name & mobile
        EmployeeProfile.objects.create(
            user=user,
            full_name=full_name,
            phone=mobile,
            role="WAITER",   # default role; admin can change later
            is_active=True,
        )

        login(request, user)
        return redirect("home")

    return render(request, "signup.html", ctx)


def login_view(request):
    ctx = build_base_context(request)

    if request.method == "POST":
        identifier = request.POST.get("identifier", "").strip()
        password = request.POST.get("password")

        user = None

        # detect type of identifier
        if "@" in identifier:
            # treat as email
            try:
                user = User.objects.get(email__iexact=identifier)
            except User.DoesNotExist:
                user = None
        elif identifier.isdigit():
            # treat as mobile number
            profile = EmployeeProfile.objects.filter(phone=identifier).select_related("user").first()
            if profile:
                user = profile.user
        else:
            # treat as username
            try:
                user = User.objects.get(username__iexact=identifier)
            except User.DoesNotExist:
                user = None

        if user is not None:
            # authenticate using username (Django requires username + password)
            auth_user = authenticate(request, username=user.username, password=password)
            if auth_user is not None:
                login(request, auth_user)
                return redirect("home")

        ctx.update({
            "error": "Invalid credentials. Please check and try again.",
            "identifier": identifier,
        })
        return render(request, "login.html", ctx)

    return render(request, "login.html", ctx)


def logout_view(request):
    logout(request)
    return redirect("login")


# ---------- Basic pages ----------

@login_required(login_url="login")
def home(request):
    ctx = build_base_context(request)
    return render(request, "home.html", ctx)


@login_required(login_url="login")
def menu(request):
    categories = Category.objects.all().order_by("name")
    items = MenuItem.objects.filter(is_available=True).order_by("category_id", "name")

    ctx = build_base_context(request)
    ctx.update({
        "categories": categories,
        "items": items,
    })
    return render(request, "menu.html", ctx)


@login_required(login_url="login")
@role_required(["WAITER", "MANAGER", "CASHIER"])
def tables_view(request):
    tables = RestaurantTable.objects.all().order_by("table_number")

    ctx = build_base_context(request)
    ctx.update({"tables": tables})
    return render(request, "tables.html", ctx)




@login_required(login_url="login")
@role_required(["WAITER", "MANAGER"])
@transaction.atomic
def create_order(request):
    tables = RestaurantTable.objects.filter(is_available=True).order_by("table_number")
    items = MenuItem.objects.filter(is_available=True).order_by("category_id", "name")

    ctx = build_base_context(request)
    ctx.update({
        "tables": tables,
        "items": items,
        "selected_table": None,
    })

    if request.method == "POST":
        table_id = request.POST.get("table")

        if not table_id:
            messages.error(request, "Please select a table.")
            return render(request, "create_order.html", ctx)

        table = RestaurantTable.objects.get(id=table_id)

        # collect selected items with quantities
        selected_items = []
        for item in items:
            qty_str = request.POST.get(f"qty_{item.id}")
            if qty_str:
                try:
                    qty = int(qty_str)
                except ValueError:
                    qty = 0
                if qty > 0:
                    selected_items.append((item, qty))

        if not selected_items:
            messages.error(request, "Please select at least one item with quantity.")
            ctx["selected_table"] = table
            return render(request, "create_order.html", ctx)

        # create order
        order = Orders.objects.create(
            table_id=table.id,
            status="PENDING",
            notes="",
            created_at=timezone.now(),
        )

        # create order items
        for item, qty in selected_items:
            OrderItem.objects.create(
                order_id=order.id,
                menu_item_id=item.id,
                quantity=qty,
                price_at_order=item.price,
            )

        # mark table as occupied
        table.is_available = False
        table.save()

        messages.success(
            request, f"Order #{order.id} created for Table {table.table_number}."
        )
        return redirect("tables")

    return render(request, "create_order.html", ctx)


@login_required(login_url="login")
@role_required(["WAITER", "KITCHEN", "CASHIER", "MANAGER"])
def orders_list(request):
    orders = Orders.objects.select_related("table").order_by("-created_at")

    ctx = build_base_context(request)
    ctx.update({"orders": orders})
    return render(request, "orders_list.html", ctx)


@login_required(login_url="login")
@role_required(["WAITER", "KITCHEN", "CASHIER", "MANAGER"])
def order_detail(request, order_id):
    order = get_object_or_404(Orders.objects.select_related("table"), pk=order_id)
    items = OrderItem.objects.select_related("menu_item").filter(order_id=order.id)

    total = 0
    for it in items:
        total += it.quantity * it.price_at_order

    ctx = build_base_context(request)
    ctx.update({
        "order": order,
        "items": items,
        "total": total,
    })
    return render(request, "order_detail.html", ctx)


@login_required(login_url="login")
@role_required(["CASHIER", "MANAGER"])
def mark_order_paid(request, order_id):
    if request.method != "POST":
        return redirect("order_detail", order_id=order_id)

    order = get_object_or_404(Orders.objects.select_related("table"), pk=order_id)

    if order.status == "PAID":
        messages.info(request, "This order is already PAID.")
        return redirect("order_detail", order_id=order.id)

    order.status = "PAID"
    order.save()

    if order.table:
        order.table.is_available = True
        order.table.save()

    messages.success(
        request, f"Order #{order.id} marked as PAID and table freed."
    )
    return redirect("orders_list")


# ---------- Kitchen views ----------

@login_required(login_url="login")
@role_required(["KITCHEN", "MANAGER"])
def kitchen_view(request):
    orders = Orders.objects.filter(
        Q(status="PENDING") | Q(status="IN_PROGRESS")
    ).select_related("table").order_by("created_at")

    ctx = build_base_context(request)
    ctx.update({"orders": orders})
    return render(request, "kitchen.html", ctx)


@login_required(login_url="login")
@role_required(["KITCHEN", "MANAGER"])
def set_order_inprogress(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Orders, id=order_id)
        order.status = "IN_PROGRESS"
        order.save()
        messages.success(request, f"Order #{order.id} is now IN PROGRESS.")
    return redirect("kitchen_view")


@login_required(login_url="login")
@role_required(["KITCHEN", "MANAGER"])
def set_order_served(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Orders, id=order_id)
        order.status = "SERVED"
        order.save()
        messages.success(request, f"Order #{order.id} marked as SERVED.")
    return redirect("kitchen_view")



#04/12/2025 Created 
#updated 9/12\2025 
#Update 10/12/2025
# views.py (only relevant imports + view)
# views.py


# views.py



@login_required(login_url="login")
@role_required(["MANAGER"])
def dashboard_view(request):
    ctx = build_base_context(request)
    today = timezone.localdate()

    # Restaurant start date
    first_order = Orders.objects.filter(status="PAID").order_by("created_at").first()
    min_date = first_order.created_at.date() if first_order else today
    max_date = today

    mode = request.GET.get("mode")
    range_key = request.GET.get("range")

    # Decide date range
    if mode == "range":
        try:
            date_from = timezone.datetime.strptime(
                request.GET.get("start_date"), "%Y-%m-%d"
            ).date()
            date_to = timezone.datetime.strptime(
                request.GET.get("end_date"), "%Y-%m-%d"
            ).date()
        except Exception:
            date_from = date_to = today

        if date_from > date_to:
            date_from, date_to = date_to, date_from

        date_from = max(date_from, min_date)
        date_to = min(date_to, max_date)

        range_label = "Single Day" if date_from == date_to else "Custom Range"

    else:
        range_key = range_key or "today"

        if range_key == "yesterday":
            date_from = date_to = today - timedelta(days=1)
        elif range_key == "last5":
            date_from = today - timedelta(days=4)
            date_to = today
        elif range_key == "last10":
            date_from = today - timedelta(days=9)
            date_to = today
        elif range_key == "last30":
            date_from = today - timedelta(days=29)
            date_to = today
        else:
            date_from = date_to = today
            range_key = "today"

        range_label = range_key.replace("last", "Last ").title()

    # Fetch orders
    orders = (
        Orders.objects.filter(
            status="PAID",
            created_at__date__gte=date_from,
            created_at__date__lte=date_to,
        )
        .prefetch_related("orderitem_set__menu_item__category")
    )

    total_orders = orders.count()
    total_sales = 0
    total_items_sold = 0

    daily_sales = defaultdict(float)
    item_sales = defaultdict(int)
    category_sales = defaultdict(int)

    for order in orders:
        order_total = 0
        for oi in order.orderitem_set.all():
            line = float(oi.price_at_order) * oi.quantity
            order_total += line
            total_items_sold += oi.quantity

            if oi.menu_item:
                item_sales[oi.menu_item.name] += oi.quantity
                if oi.menu_item.category:
                    category_sales[oi.menu_item.category.name] += oi.quantity

        daily_sales[order.created_at.date()] += order_total
        total_sales += order_total

    sales_labels = [d.strftime("%Y-%m-%d") for d in sorted(daily_sales)]
    sales_values = [round(daily_sales[d], 2) for d in sorted(daily_sales)]

    top_items = sorted(item_sales.items(), key=lambda x: x[1], reverse=True)[:5]
    top_items_labels = [i[0] for i in top_items]
    top_items_values = [i[1] for i in top_items]

    categories = sorted(category_sales.items(), key=lambda x: x[1], reverse=True)
    category_labels = [c[0] for c in categories]
    category_values = [c[1] for c in categories]

    ctx.update({
        "range_key": range_key,
        "mode": mode,
        "range_label": range_label,
        "date_from": date_from,
        "date_to": date_to,
        "min_date": min_date,
        "max_date": max_date,

        "total_orders": total_orders,
        "total_sales": round(total_sales, 2),
        "total_items_sold": total_items_sold,
        "top_item_name": top_items_labels[0] if top_items_labels else None,

        "sales_labels_json": json.dumps(sales_labels),
        "sales_values_json": json.dumps(sales_values),
        "top_items_labels_json": json.dumps(top_items_labels),
        "top_items_values_json": json.dumps(top_items_values),
        "category_labels_json": json.dumps(category_labels),
        "category_values_json": json.dumps(category_values),
    })

    return render(request, "dashboard.html", ctx)
