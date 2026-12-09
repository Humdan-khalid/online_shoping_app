class DatabaseError(Exception):
    pass

class UserAlreadyExist(Exception):
    pass

class DatabaseConnectionFailed(Exception):
    pass

class UserNotFound(Exception):
    pass

class InvalidCredentials(Exception):
    pass

class AdminAlreadyExist(Exception):
    pass

class AdminNotFound(Exception):
    pass

class SellerAlreadyExist(Exception):
    pass

class SellerNotExist(Exception):
    pass

class InvalidToken(Exception):
    pass

class UnauthorizedSeller(Exception):
    pass

class ProductNotFound(Exception):
    pass

class StockUpdateConfilct(Exception):
    pass

class ProductOutOfStock(Exception):
    pass

class InvalidQuantity(Exception):
    pass

class SellerProductNotFound(Exception):
    pass

class TokenExpired(Exception):
    pass

class ProductAlreadyInactivate(Exception):
    pass

class ProductAlreadyDeactivate(Exception):
    pass

class DuplicateSellerData(Exception):
    pass

class DuplicateUserData(Exception):
    pass

class DuplicateAdminData(Exception):
    pass

class RequestQuantityExceedsStock(Exception):
    pass
