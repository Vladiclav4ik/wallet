var ctx = document.getElementById('earn').getContext('2d');
var myChart = new Chart(ctx, {
    type: 'bar',
    data: {
        labels: earn_keys,
        datasets: [{
            label: 'Доходы',
            data: earn_values,
            backgroundColor: '#56B4D3',
            borderWidth: 1
        }]
    },
    options: {
        title: {
            display: false,
            text: 'Рубли',
            position: 'bottom',
            fontSize: 16,
            padding: 20
        },
        scales: {
            yAxes: [{
                ticks: {
                    min: 75
                }
            }]
        },
        maintainAspectRatio: false,
        responsive: false
    }
});

var ctx1 = document.getElementById('spend').getContext('2d');
var myChart1 = new Chart(ctx1, {
    type: 'bar',
    data: {
        labels: spend_keys,
        datasets: [{
            label: 'Расходы',
            data: spend_values,
            backgroundColor: '#d11b1b',
            borderWidth: 1
        }]
    },
    options: {
        title: {
            display: false,
            text: 'Рубли',
            position: 'bottom',
            fontSize: 16,
            padding: 20
        },
        scales: {
            yAxes: [{
                ticks: {
                    min: 75
                }
            }]
        },
        maintainAspectRatio: false,
        responsive: false
    }
});