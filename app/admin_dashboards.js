function drawPieChart(data) {
    // Define the labels for the pie chart
    const labels = ['nvidia: nemotron 3 ultra (free)', 'google : gemini 4 31b (free)', 'nvidia: nemotron 3 nano omini (free)'];

    // Define the data for the pie chart
    const datasets = [{
        label: 'Model Usage',
        backgroundColor: [
            'rgba(255, 99, 132, 0.2)',
            'rgba(54, 162, 235, 0.2)',
            'rgba(75, 192, 192, 0.2)'
        ],
        borderColor: [
            'rgba(255, 99, 132, 1)',
            'rgba(54, 162, 235, 1)',
            'rgba(75, 192, 192, 1)'
        ],
        borderWidth: 1,
        data: [
            // Add the usage of each model for each week in three months
            0.2, 0.4, 0.3, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
            0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0
        ]
    }];

    // Create the chart
    const ctx = document.getElementById('pieChart').getContext('2d');
    const myPieChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: datasets
        },
        options: {
            responsive: true,
            title: {
                display: true,
                text: 'Model Usage'
            }
        }
    });
}

function drawLineChart(data) {
    // Define the labels for the x-axis (weeks)
    const weeks = Array.from({ length: 26 }, (_, i) => i + 1);

    // Define the data for the y-axis (number of users per week)
    const newUsersPerWeek = [
        5, 8, 10, 12, 14, 20, 18, 21, 22, 35,
        26, 28
    ];

    // Create the chart
    const ctx = document.getElementById('lineChart').getContext('2d');
    const myLineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: weeks,
            datasets: [{
                label: 'Number of Users per Week',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                borderColor: 'rgba(75, 192, 192, 1)',
                borderWidth: 1,
                data: newUsersPerWeek
            }]
        },
        options: {
            responsive: true,
            title: {
                display: true,
                text: 'Number of Users per Week'
            }
        }
    });
}