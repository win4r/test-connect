# PostgreSQL 通过 ngrok 连接验证 Demo
# 适用于连接到 Google Colab 上的 PostgreSQL 数据库

import psycopg2
from psycopg2 import sql
import sys

# ==============================================
# 连接配置 - 根据你的 ngrok 信息修改
# ==============================================

# ngrok 连接信息
NGROK_HOST = "4.tcp.ngrok.io"  # 你的 ngrok 主机
NGROK_PORT = 19411             # 你的 ngrok 端口

# 数据库连接信息
DB_CONFIG = {
    'host': NGROK_HOST,
    'port': NGROK_PORT,
    'user': 'postgres',
    'password': 'password123',
    'database': 'demo_db'
}

# ==============================================
# 连接测试函数
# ==============================================

def test_connection():
    """测试数据库连接"""
    try:
        print("🔄 正在连接数据库...")
        print(f"   主机: {DB_CONFIG['host']}")
        print(f"   端口: {DB_CONFIG['port']}")
        print(f"   数据库: {DB_CONFIG['database']}")
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 测试连接
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ 连接成功!")
        print(f"   PostgreSQL 版本: {version.split(',')[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        print(f"❌ 连接失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False

# ==============================================
# 查询验证函数
# ==============================================

def execute_demo_queries():
    """执行3条验证查询"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("\n" + "="*60)
        print("📊 执行验证查询")
        print("="*60)
        
        # 查询1: 查看所有用户信息
        print("\n🔍 查询1: 显示所有用户信息")
        query1 = """
        SELECT id, name, email, age 
        FROM users 
        ORDER BY id;
        """
        
        cursor.execute(query1)
        users = cursor.fetchall()
        
        print("SQL:", query1.strip())
        print("结果:")
        print("ID | 姓名 | 邮箱 | 年龄")
        print("-" * 40)
        for user in users:
            print(f"{user[0]:2d} | {user[1]:4s} | {user[2]:15s} | {user[3]:2d}")
        print(f"总计: {len(users)} 条记录")
        
        # 查询2: 查看产品信息和价格统计
        print("\n🔍 查询2: 产品信息和价格统计")
        query2 = """
        SELECT 
            name, 
            price, 
            category,
            CASE 
                WHEN price < 100 THEN '便宜'
                WHEN price < 1000 THEN '中等'
                ELSE '昂贵'
            END as price_level
        FROM products 
        ORDER BY price DESC;
        """
        
        cursor.execute(query2)
        products = cursor.fetchall()
        
        print("SQL:", query2.strip())
        print("结果:")
        print("产品名 | 价格 | 分类 | 价格等级")
        print("-" * 50)
        for product in products:
            print(f"{product[0]:8s} | {product[1]:6.2f} | {product[2]:6s} | {product[3]}")
        print(f"总计: {len(products)} 条记录")
        
        # 查询3: 统计分析查询
        print("\n🔍 查询3: 数据统计分析")
        query3 = """
        SELECT 
            '用户统计' as 类型,
            COUNT(*) as 总数,
            AVG(age)::numeric(10,1) as 平均年龄,
            MIN(age) as 最小年龄,
            MAX(age) as 最大年龄
        FROM users
        
        UNION ALL
        
        SELECT 
            '产品统计' as 类型,
            COUNT(*) as 总数,
            AVG(price)::numeric(10,2) as 平均价格,
            MIN(price) as 最低价格,
            MAX(price) as 最高价格
        FROM products;
        """
        
        cursor.execute(query3)
        stats = cursor.fetchall()
        
        print("SQL:", query3.strip())
        print("结果:")
        print("类型 | 总数 | 平均值 | 最小值 | 最大值")
        print("-" * 45)
        for stat in stats:
            print(f"{stat[0]:6s} | {stat[1]:4d} | {stat[2]:7.2f} | {stat[3]:6.2f} | {stat[4]:7.2f}")
        
        cursor.close()
        conn.close()
        
        print("\n✅ 所有查询执行完成!")
        return True
        
    except psycopg2.Error as e:
        print(f"❌ 查询执行失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False

# ==============================================
# 交互式查询函数
# ==============================================

def interactive_query():
    """交互式SQL查询"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("\n" + "="*60)
        print("🔧 交互式查询模式")
        print("输入 'quit' 退出，输入 'tables' 查看表结构")
        print("="*60)
        
        while True:
            query = input("\nSQL> ").strip()
            
            if query.lower() == 'quit':
                break
            elif query.lower() == 'tables':
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public';
                """)
                tables = cursor.fetchall()
                print("可用表格:")
                for table in tables:
                    print(f"  - {table[0]}")
                    
                    # 显示表结构
                    cursor.execute(f"""
                        SELECT column_name, data_type 
                        FROM information_schema.columns 
                        WHERE table_name = '{table[0]}';
                    """)
                    columns = cursor.fetchall()
                    for col in columns:
                        print(f"    {col[0]} ({col[1]})")
                continue
            elif not query:
                continue
            
            try:
                cursor.execute(query)
                
                if cursor.description:  # SELECT 查询
                    results = cursor.fetchall()
                    if results:
                        # 打印列名
                        columns = [desc[0] for desc in cursor.description]
                        print(" | ".join(columns))
                        print("-" * (len(" | ".join(columns))))
                        
                        # 打印数据
                        for row in results:
                            print(" | ".join(str(cell) for cell in row))
                        print(f"\n总计: {len(results)} 条记录")
                    else:
                        print("查询无结果")
                else:  # INSERT/UPDATE/DELETE 等
                    conn.commit()
                    print(f"执行成功，影响 {cursor.rowcount} 行")
                    
            except psycopg2.Error as e:
                print(f"❌ SQL 错误: {e}")
                conn.rollback()
        
        cursor.close()
        conn.close()
        print("👋 退出交互模式")
        
    except Exception as e:
        print(f"❌ 交互模式错误: {e}")

# ==============================================
# 主程序
# ==============================================

def main():
    """主程序入口"""
    print("🚀 PostgreSQL ngrok 连接验证工具")
    print("="*60)
    
    # 1. 测试连接
    if not test_connection():
        print("\n❌ 无法连接数据库，请检查:")
        print("   1. Colab 中的 PostgreSQL 是否正在运行")
        print("   2. ngrok 隧道是否活跃")
        print("   3. 连接信息是否正确")
        sys.exit(1)
    
    # 2. 执行验证查询
    if not execute_demo_queries():
        print("❌ 查询执行失败")
        sys.exit(1)
    
    # 3. 提供交互模式选项
    print("\n" + "="*60)
    choice = input("是否进入交互式查询模式? (y/n): ").strip().lower()
    if choice in ['y', 'yes']:
        interactive_query()
    
    print("\n🎉 Demo 完成!")

# ==============================================
# 快速测试函数
# ==============================================

def quick_test():
    """快速连接测试"""
    print("⚡ 快速连接测试")
    if test_connection():
        print("✅ 连接正常，可以使用!")
    else:
        print("❌ 连接失败，请检查配置")

# 运行主程序
if __name__ == "__main__":
    # 取消注释下面一行进行快速测试
    # quick_test()
    
    # 运行完整demo
    main()

# ==============================================
# 使用说明
# ==============================================

"""
📖 使用说明:

1. 修改顶部的连接配置 (NGROK_HOST 和 NGROK_PORT)
2. 确保 Colab 中的数据库和 ngrok 隧道正在运行
3. 运行此脚本: python ngrok_client_demo.py

🔧 可用函数:
- main(): 运行完整演示
- quick_test(): 快速连接测试
- test_connection(): 仅测试连接
- execute_demo_queries(): 仅执行验证查询
- interactive_query(): 交互式查询模式

💡 提示:
- 确保安装了 psycopg2: pip install psycopg2-binary
- 如果连接失败，检查 ngrok 隧道状态
- 在交互模式中输入 'tables' 查看表结构
"""
