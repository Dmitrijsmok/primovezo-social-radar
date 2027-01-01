import pytest

from harken.language import looks_latvian


@pytest.mark.parametrize(
    "text",
    [
        "Kuru platformu izvēlēties interneta veikalam?",
        "Pārdod rotaļlietu veikalu un e-komercijas biznesu Rīgā",
        "SHOPIFY IR PĀRĀK DĀRGS",
        "Gribu atvert savu veikalu, ko ieteiktu - Shopify vai kaut ko citu",
        "Sveiki, mekleju kadu, kas taisa majaslapu ar maksajumiem",
    ],
)
def test_latvian_posts_are_recognized(text):
    assert looks_latvian(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "Looking for an ecommerce platform, Shopify or WooCommerce?",
        "internet, do your magic and help us find these little munchkins",
        "Vale-presente com cliente vai travar em fevereiro",
        "Amém, taisa. Que ele continue colocando pessoas boas no seu caminho",
        "Voy a ir con Shopify para mi tienda, es un buen plan para empezar a vender ahora",
        "tumhara store khoobsurat hai, lekin order kyun nahi aata?",
        "Mình đang tìm hiểu Shopify để bán hàng online",
        "Ищу платформу для интернет-магазина вместо Shopify",
        "The Shopify nav menu is broken again after the latest theme update today",
        "Shopify vai Mozello?",
        "",
        None,
    ],
)
def test_posts_without_latvian_signal_are_rejected(text):
    assert looks_latvian(text) is False
