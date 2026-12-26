from dataclasses import dataclass

from database.crud import CrudFurniture
from services.catalog import CatalogService


@dataclass(frozen=True)
class Services:
    catalog: CatalogService


def create_services(crud: CrudFurniture | None = None) -> Services:
    return Services(catalog=CatalogService(crud or CrudFurniture()))


services = create_services()
