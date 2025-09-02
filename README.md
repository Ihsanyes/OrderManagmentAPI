-------------------A simple Order Management API using Django + Django REST Framework with role-based authentication.

*  Admin: can create and manage products, users and orders.
*  Customer: can register, log in,view product list and place/view their own orders.

  -------------------------------------------


  # Auth & User

   * POST/register/ --> Register new Users(Customer by default).
                  {
                    "username": "ihsan",
                    "password": "12345678",
                    "email":"ihsan@gmail.com"
                  }

   * POST/login/ --> Login all Users(Admin,Customer).
                        {
                          "username": "ihsan",
                          "password": "12345678"
                        }
                        # Response
                        {
                          "token": "your_jwt_token_here"
                        }
   * POST/users/ --> Admin can create new users.
   * GET/users/ --> Admin can view all users.
     
   * GET/users/{id}/ --> Admin can see the specific user.
   * PUT or PATCH/users/{id}/ --> Admin can edit user details with Roles.
                    {
                      "username": "ihsan",
                      "email":"ihsan@gmail.com",
                      "role":"ADMIN"
                    }
   * DELETE/users/{id}/ --> Admin can delete user.

     # Products Based Actions

   * POST/products/ --> Admin can add new products.
         -Example:
                        {
                          "name": "Dell XPS 15",
                          "description": "High-performance laptop with OLED display",
                          "price": "1799.00",
                          "is_active": true
                        }
   * GET/products/ --> All users can see the products listed.
     
   * GET/products/{id}/ --> All users can see the specific Product.
   * PUT or PATCH/products/{id}/ --> Admin can edit Product details.
                        {
                          "name": "Dell XPS 15",
                          "description": "High-performance laptop with OLED display",
                          "price": "17999.00",
                          "is_active": true
                        }
   * DELETE/products/{id}/ --> Admin can delete Product.
 
     # Orders Based Actions

   * POST/orders/ --> All users can make orders with multiple items.
         -Example:
                      {
                        "add_items": [
                          { "product": 1, "quantity": 2 },
                          { "product": 3, "quantity": 1 }
                        ]
                      }
   * GET/orders/ --> Admin can see all the orders listed, customers can only see their own orders.
 
   * GET/orders/{id}/ --> Admin and Order Owner can see the specific Order.
   * PATCH/orders/{id}/ --> Admin can Update all Orders with update Order STATUS like PENDING, PROCESSING, COMPLETED, CANCELED.
                      {
                        "add_items": [
                          { "product": 1, "quantity": 1 },
                          { "product": 3, "quantity": 3 }
                        ]
                      }
   * DELETE/orders/{id}/ --> Admin can Delete all Orders.
     
------------------------------------------------------------


  ##   Permissions

  * IsAdmin -->  Grants access only to Admin users.
  * ReadOnlyOrAdmin --> Read access to all, full access only for Admins.



