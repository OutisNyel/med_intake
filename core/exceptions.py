"""异常体系"""

class MyBaseException(Exception):
    """基础异常类"""
    pass

class LLMException(MyBaseException):
    """LLM相关异常"""
    pass

class AgentException(MyBaseException):
    """Agent相关异常"""
    pass

class ConfigException(MyBaseException):
    """配置相关异常"""
    pass

class ToolException(MyBaseException):
    """工具相关异常"""
    pass
