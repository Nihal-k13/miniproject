$('.plus-cart').click(function(){
    var id = $(this).attr("pid").toString();
    var quantityElement = document.getElementById('quantity-' + id);
    var amountElement = document.getElementById('amount-' + id);

    $.ajax({
        type: "GET",
        url: "pluscart",
        data: {
            prod_id: id
        },
        success: function(data){
            quantityElement.innerText = data.quantity;
            amountElement.innerText = "$" + data.amount;
            document.getElementById("cart-total").innerText = "$" + (data.totalamount - 89);
            document.getElementById("cart-total-amount").innerText = data.totalamount - 89;
            document.getElementById("grand-total").innerText = "$" + data.totalamount;
        }
    })
});
