"""Version Control"""

__srv__ = 'VRS-DBService'
__ver__ = ['1', '0', '0']
__ver_str__ = '.'.join(__ver__)


def service_name() -> str:
    """
    Get service name
    """
    return __srv__


def version() -> str:
    """
    Get version
    """
    return __ver_str__
