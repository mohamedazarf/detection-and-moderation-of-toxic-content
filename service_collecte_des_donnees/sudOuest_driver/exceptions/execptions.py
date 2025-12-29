# exceptions.py

class NotFound(Exception):
    '''Profile not found'''
    pass


class LoginRequired(Exception):
    '''ProjectName requires a login to see this'''
    pass


class LoginError(Exception):
    '''Failed to log in'''
    pass


class TemporarilyBanned(Exception):
    '''User account temporarily banned'''
    pass


class AccountDisabled(Exception):
    '''User account disabled'''
    pass


class InvalidCookies(Exception):
    '''Cookies are invalid'''
    pass


class UnexpectedResponse(Exception):
    '''ProjectName served something weird'''
    pass
