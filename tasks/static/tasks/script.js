const modal = document.getElementById('delete-modal');
const cancelButton = document.getElementById('cancel-delete');
const deleteForm = document.getElementById('confirm-delete-form');

const deleteButtons = document.querySelectorAll('.open-delete-modal');

deleteButtons.forEach(button => {
    button.addEventListener('click', function() {
    const url= this.dataset.url;

    deleteForm.action = url;
    modal.classList.add('active');
    });
});

cancelButton.addEventListener('click', function() {
    modal.classList.remove('active');
});