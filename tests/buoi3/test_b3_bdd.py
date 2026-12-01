"""Buoi 3 - BDD with pytest-bdd. Step definitions only call page objects (no new locators here).

Run:  pytest tests/buoi3 -v
Each Examples row becomes its own pytest test - read the test names in the output.
"""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when
from pages.product_page import ProductPage
from pages.cart_page import CartPage

from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui]

# Paths are relative to bdd_features_base_dir in pytest.ini (tests/buoi3/features)
# TODO B3.4: add "cart.feature" here once you have written it
scenarios("search.feature")
scenarios("cart.feature")

# ---------------------------------------------------------------- given (B3.1: read and run)
@given("I am on the home page", target_fixture="home")
def home(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    return home


@when(parsers.parse('I search for "{keyword}"'))
def search(home, keyword):
    home.search(keyword)


@then(parsers.parse('every product name contains "{keyword}"'))
def names_contain(home, keyword):
    expect(home.search_completed).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names and all(keyword.lower() in n.lower() for n in names), names


# ---------------------------------------------------------------- B3.2: the two missing steps
@then(parsers.parse('the search caption mentions "{keyword}"'))
def search_caption_mentions(home, keyword):
    expect(home.search_caption).to_contain_text(keyword)


@then(parsers.parse('I see the message "{message}"'))
def see_message(home, message):
    expect(home.no_results).to_contain_text(message)

# ---------------------------------------------------------------- B3.4: steps for cart.feature
# Hints:
#   - "When I open the product ..." returns a ProductPage: use target_fixture="product_page"
#   - read the unit price BEFORE adding to the cart and keep it: target_fixture="unit_price"
#   - numbers in steps: parsers.parse("... quantity {quantity:d}")
# ---------------------------------------------------------------- B3.4: Cart steps

@given("the customer is on the product listing page", target_fixture="home")
def customer_on_product_listing(page):
    return HomePage(page).open()


@when(parsers.parse('the customer searches for "{keyword}"'))
def customer_searches(home, keyword):
    home.search(keyword)


@when(parsers.parse('the customer opens the "{product}" product'),
      target_fixture="product_page")
def customer_opens_product(home, product):
    return home.open_product(product)


@when(parsers.parse("the customer adds {quantity:d} units to the cart"),
      target_fixture="unit_price")
def customer_adds_to_cart(product_page, quantity):
    unit_price = product_page.price()
    product_page.add_to_cart(quantity)
    return unit_price


@then(
    parsers.parse("the shopping cart contains {quantity:d} units of the product"),
    target_fixture="cart"
)
def cart_contains_quantity(product_page, quantity):
    cart = product_page.go_to_cart()
    expect(cart.quantities).to_have_value(str(quantity))
    return cart


@then(parsers.parse(
    "the line total equals the unit price multiplied by {quantity:d}"
))
def line_total_is_correct(cart, unit_price, quantity):
    expected = unit_price * quantity
    actual = cart.line_totals()[0]
    assert actual == pytest.approx(expected, abs=0.01)


@then("the cart total equals the sum of the line prices")
def cart_total_is_correct(cart):
    assert cart.total_value() == pytest.approx(
        sum(cart.line_totals()), abs=0.01
    )