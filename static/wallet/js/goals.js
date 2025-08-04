if(window.history.replaceState){window.history.replaceState({}, document.title, window.location.href);}
const goals_form = document.getElementById('id_goals');
goals_form.addEventListener("submit", function(event){
    event.preventDefault();
    goals_form.submit();
    window.window_goals.close();
});

var buttons = document.querySelectorAll('.delete-button');
    buttons.forEach(function(button){
    button.addEventListener('click', function(event) {
        var container = button.closest('.container');
        if (container) {
            var id = container.getAttribute('id');
            var xhr = new XMLHttpRequest();
            xhr.open('POST', '/delete_item/' + id + '/');
            xhr.setRequestHeader('Content-Type', 'application/json');
            xhr.onload = function() {
                if (xhr.status === 200) {
                    container.remove();
                }
            };
            xhr.send(JSON.stringify({'id': id}));
        }
    });
});