import pytest

from harken.language import looks_latvian


@pytest.mark.parametrize(
    "text",
    [
        "Kuru platformu izvēlēties interneta veikalam?",
        "Man Shopify daudz vairāk nepatīk par Mozello.",
        "Shopify vai Mozello?",
        "Gribu atvert savu veikalu, ko ieteiktu - Shopify vai kaut ko citu",
        "SHOPIFY IR PĀRĀK DĀRGS",
    ],
)
def test_latvian_posts_are_recognized(text):
    assert looks_latvian(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "Looking for an ecommerce platform, Shopify or WooCommerce?",
        "Mình đang tìm hiểu Shopify để bán hàng online",
        "Ищу платформу для интернет-магазина вместо Shopify",
        "Voy a ir con Shopify para mi tienda, es un buen plan para empezar a vender ahora",
        "The Shopify nav menu is broken again after the latest theme update today",
        "https://shopify.com/pricing",
        "",
        None,
    ],
)
def test_posts_without_latvian_signal_are_rejected(text):
    assert looks_latvian(text) is False
