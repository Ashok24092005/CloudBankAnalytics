document.addEventListener("DOMContentLoaded", function () {

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const amountInput = form.querySelector('input[name="amount"]');

            if (amountInput) {
                const amount = Number(amountInput.value);

                if (
                    !Number.isFinite(amount) ||
                    amount <= 0 ||
                    amount > 100000 ||
                    !/^\d+(\.\d{1,2})?$/.test(amountInput.value)
                ) {
                    event.preventDefault();
                    alert("Enter a valid amount between 0.01 and 100000, with up to two decimal places.");
                    return;
                }
            }

            const recipientInput = form.querySelector('input[name="recipient_email"]');

            if (recipientInput) {
                const confirmed = confirm(
                    "Are you sure you want to transfer money to " +
                    recipientInput.value + "?"
                );

                if (!confirmed) {
                    event.preventDefault();
                }
            }

        });

    });

});
