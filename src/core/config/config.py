import os

from pydantic import field_validator, EmailStr, SecretStr, Field
from pydantic import BaseModel, MySQLDsn
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

#
load_dotenv()


class RunConfig(BaseModel):
    host: str = "localhost"
    http_port: int = 8000


class ApiPrefix(BaseModel):
    prefix: str = "/api"


class ApiV1Prefix(BaseModel):
    prefix_v1: str = "/api/v1"


class ApiV1PrefixAdmin(BaseModel):
    # base: ApiV1Prefix = ApiV1Prefix()
    auth: str = "/auth"
    admin: str = "/admin"
    admins: str = "/admins"
    users: str = "/users"
    students: str = "/students"
    employers: str = "/employers"


class ApiConfig(BaseModel):
    v1_base: ApiV1Prefix = ApiV1Prefix()
    v1_admin: ApiV1PrefixAdmin = ApiV1PrefixAdmin()

    @property
    def admin_auth_prefix(self) -> str:
        return f"{self.v1_base.prefix_v1}{self.v1_admin.auth}{self.v1_admin.admin}"

    @property
    def admin_auth_prefix_login(self) -> str:
        return f"{self.v1_base.prefix_v1}{self.v1_admin.admin}{self.v1_admin.auth}"

    @property
    def admin_admins_prefix(self) -> str:
        return f"{self.v1_base.prefix_v1}{self.v1_admin.admin}{self.v1_admin.admins}"

    @property
    def admin_users_prefix(self) -> str:
        return f"{self.v1_base.prefix_v1}{self.v1_admin.admin}{self.v1_admin.users}"

    @property
    def admin_students_prefix(self) -> str:
        return f"{self.v1_base.prefix_v1}{self.v1_admin.admin}{self.v1_admin.students}"


class DBConfig(BaseModel):
    url: MySQLDsn


class DBSettings(BaseModel):
    # model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="allow")
    db_name: str
    db_user: str
    db_password: SecretStr
    db_host: str
    db_port: int
    db_echo: bool = False
    db_echo_pool: bool = False
    db_pool_size: int = 50
    db_max_overflow: int = 20

    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    @property
    def db_url(self):
        return f"mysql+asyncmy://{self.db_user}:{self.db_password.get_secret_value()}@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"


class JWTSettings(BaseModel):
    jwt_secret: str
    jwt_algorithm: str
    jwt_access_time: int
    jwt_refresh_days: int

    # model_config = SettingsConfigDict(
    #     env_file="../.env",
    #     env_file_encoding="utf-8",
    #     extra="allow"
    # )

    @field_validator("jwt_algorithm")
    def validate_algorithm(cls, v: str) -> str:
        if v not in ["HS256", "HS512"]:
            raise ValueError("Algorithm must be HS256 or HS512")
        return v


# class Settings(BaseSettings):
#     database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"
#     secret_key: str = "secret_key"
#     algorithm: str = "HS256"
#     mail_username: str = "admin"
#     mail_password: str = "secretPassword"
#     mail_from: EmailStr = "example@meta.ua"
#     mail_port: str = "465"
#     mail_server: str = "smtp.meta.ua"
#     mail_from_name: str = "Desired Name"
#     mail_starttls: str = "False"
#     use_credentials: str = "True"
#     validate_serts: str = "True"
#     template_folder: str = "templates"
#     redis_host: str = "localhost"
#     redis_port: str = "6379"
#     redis_password: str = "secretPassword"
#     cloud_name: str = "cld_name"
#     api_key: str = "api_key"
#     api_secret: str = "your_api_secret"
#
#     model_config = ConfigDict(extra="allow", env_file = ".env", env_file_encoding = 'utf-8')
#
#     @field_validator("algorithm")
#     def validate_algorithm(cls, v: str) -> str:
#         if v not in ["HS256", "HS512"]:
#             raise ValueError("Algorithm must be HS256 or HS512")
#         return v
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="../../.env",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_GRETA__",
    )
    db: DBSettings
    jwt: JWTSettings
    run: RunConfig
    # api: ApiPrefix
    api: ApiConfig


settings = Settings()
