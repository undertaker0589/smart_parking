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