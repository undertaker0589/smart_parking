// JavaScript para el dashboard del administrador donde se muestran los graficos de comparativa de ventas por usuario
enfrentar_usuarios();
function enfrentar_usuarios(){
 $.ajax({
    url: "http://127.0.0.1:5000/caja_usuario",
    type:"GET"    
 }).done(function(resp){
    var labels= [];
    var label= [];
    var nombre= [];
    var colores= [];
    var data= (resp["resultados"]);
    for(let i=0; i<data.length; i++){
      labels.push(data[i][0])
      nombre.push(data[i][1])
      colores.push(colorRGB())
    };
 var ctx = document.getElementById('myChart'); 
 var myChart = new Chart(ctx, {
    type:'bar',
    data:{
        labels: labels,
        datasets: [{
            data: nombre,
            label:"Total Por Mes",
            backgroundColor: colores,
            borderColor: ["black"],
            borderWidth:1
        },
    ],
        },
        options:{
            scales:{
                y:{
                    beginAtZero:true
                }
            }
        }
    })
    })
};

// JavaScript para el dashboard del administrador donde se muestran los graficos de ventas mensuales
caja_mes();
function caja_mes(){
 $.ajax({
    url: "http://127.0.0.1:5000//caja_mensual",
    type:"GET"    
 }).done(function(resp){
    var labels= [];
    var label= [];
    var nombre= [];
    var colores= [];
    var data= (resp["caja_mensual"]);
    for(let i=0; i<data.length; i++){
      labels.push(data[i][0])
      nombre.push(data[i][1])
      colores.push(colorRGB())
    };
 var ctx = document.getElementById('myChart2'); 
 var myChart = new Chart(ctx, {
    type:'pie',
    data:{
        labels: labels,
        datasets: [{
            data: nombre,
            label:"Total de Ventas",
            backgroundColor: colores,
            borderColor: ["black"],
            borderWidth:1
        },
    ],
        },
        options:{
            scales:{
                y:{
                    beginAtZero:true
                }
            }
        }
    })
    })
};

// funcion para generar colores aleatorios rgb
function generarNumero(numero){
return (Math.random()*numero).toFixed(0);
};
function colorRGB(){
    var coolor = "("+generarNumero(255)+"," + generarNumero(255) + "," + generarNumero(255) +")";
    return "rgb" + coolor;
};
