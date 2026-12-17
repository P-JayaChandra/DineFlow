export type OrderStatus = "Placed"|"Preparing"|"Ready"|"Served";
export type Order = {id:number; table:string; customer:string; items:string; total:number; status:OrderStatus; time:string};
export const initialOrders:Order[] = [
 {id:125,table:"T-04",customer:"Walk-in Guest",items:"2 × Chicken Biryani, 1 × Lime Soda",total:520,status:"Preparing",time:"11:42"},
 {id:126,table:"T-02",customer:"Aarav",items:"1 × Paneer Curry, 2 × Roti",total:310,status:"Placed",time:"11:45"},
 {id:127,table:"Room 204",customer:"Room Guest",items:"1 × Veg Pulao, 1 × Water",total:245,status:"Ready",time:"11:48"},
 {id:128,table:"T-08",customer:"Meera",items:"1 × Masala Dosa, 1 × Coffee",total:180,status:"Served",time:"11:50"}
];
export const menu = [
 {id:1,name:"Chicken Biryani",category:"Main Course",price:240,type:"Non-veg",available:true},
 {id:2,name:"Paneer Curry",category:"Main Course",price:180,type:"Veg",available:true},
 {id:3,name:"Veg Pulao",category:"Rice",price:150,type:"Veg",available:true},
 {id:4,name:"Masala Dosa",category:"Breakfast",price:90,type:"Veg",available:true},
 {id:5,name:"Lime Soda",category:"Beverages",price:60,type:"Veg",available:true},
 {id:6,name:"Gulab Jamun",category:"Dessert",price:70,type:"Veg",available:false}
];
export const inventory = [
 {name:"Basmati Rice",stock:18,unit:"kg",reorder:10,status:"Healthy"},
 {name:"Chicken",stock:4,unit:"kg",reorder:8,status:"Low stock"},
 {name:"Paneer",stock:6,unit:"kg",reorder:3,status:"Healthy"},
 {name:"Cooking Oil",stock:12,unit:"L",reorder:5,status:"Healthy"},
 {name:"Onions",stock:3,unit:"kg",reorder:6,status:"Low stock"}
];
