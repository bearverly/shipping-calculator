from .usps import USPSCarrier
from .ups import UPSCarrier
from .fedex import FedExCarrier
from .dhl import DHLCarrier

ALL_CARRIERS = [USPSCarrier, UPSCarrier, FedExCarrier, DHLCarrier]
