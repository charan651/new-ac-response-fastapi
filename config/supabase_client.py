from supabase import create_client
from config.config import settings

# Only regular CRUD client
supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
