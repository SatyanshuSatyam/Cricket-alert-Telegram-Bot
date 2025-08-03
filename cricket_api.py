import aiohttp
import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from config import CRICKET_API_KEY, CRICKET_API_BASE_URL, INTERNATIONAL_TEAMS, MAX_API_CALLS_PER_DAY, API_CALL_INTERVAL
import time

logger = logging.getLogger(__name__)

class CricketAPI:
    def __init__(self, api_key: str = CRICKET_API_KEY):
        self.api_key = api_key
        self.base_url = "https://api.cricapi.com/v1"
        self.session: Optional[aiohttp.ClientSession] = None
        self.api_calls_today = 0
        self.last_reset_date = datetime.now().date()
        self.last_api_call = 0
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def _check_rate_limit(self):
        """Check if we can make an API call"""
        current_date = datetime.now().date()
        
        # Reset counter if new day
        if current_date > self.last_reset_date:
            self.api_calls_today = 0
            self.last_reset_date = current_date
        
        # Check daily limit
        if self.api_calls_today >= MAX_API_CALLS_PER_DAY:
            logger.warning(f"Daily API limit reached: {self.api_calls_today}")
            return False
        
        # Check interval between calls
        current_time = time.time()
        if current_time - self.last_api_call < API_CALL_INTERVAL:
            logger.info("API call interval not met, skipping")
            return False
        
        return True
    
    async def _make_request(self, endpoint: str, params: Dict[str, Any] = None, force: bool = False) -> Dict:
        """Make API request with rate limiting"""
        if not force and not self._check_rate_limit():
            return {"data": [], "status": "rate_limited"}
        
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        url = f"{self.base_url}/{endpoint}"
        default_params = {"apikey": self.api_key, "offset": 0}
        
        if params:
            default_params.update(params)
        
        try:
            async with self.session.get(url, params=default_params, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    self.api_calls_today += 1
                    self.last_api_call = time.time()
                    logger.info(f"API call successful: {endpoint} (Calls today: {self.api_calls_today})")
                    return data
                else:
                    logger.error(f"API error {response.status}: {await response.text()}")
                    return {"data": [], "status": "error"}
                
        except asyncio.TimeoutError:
            logger.error(f"API timeout for endpoint: {endpoint}")
            return {"data": [], "status": "timeout"}
        except Exception as e:
            logger.error(f"API request failed: {str(e)}")
            return {"data": [], "status": "error"}
    
    async def get_current_matches(self, subscribed_match_ids: List[str] = None) -> List[Dict]:
        """Get current matches - used for both live scores and match listings"""
        response = await self._make_request("currentMatches", force=True)
        if response.get("status") == "rate_limited":
            logger.info("Rate limited, using cached data")
            return []
        
        matches = response.get("data", [])
        
        # If subscribed_match_ids provided, filter for subscribed matches only
        if subscribed_match_ids:
            subscribed_matches = []
            for match in matches:
                if match.get('id') in subscribed_match_ids:
                    subscribed_matches.append(match)
            logger.info(f"Found {len(subscribed_matches)} subscribed live matches")
            return subscribed_matches
        
        # Otherwise return all current matches (for /matches command)
        logger.info(f"Found {len(matches)} current matches")
        return matches
    
    async def get_matches_list(self) -> List[Dict]:
        """Get matches list using currentMatches API only"""
        # Use currentMatches API for all match listings
        matches = await self.get_current_matches()
        
        # Filter and sort matches
        from match_parser import MatchParser
        parser = MatchParser()
        
        # Filter by date (current month + next month only)
        filtered_matches = []
        for match in matches:
            match_date = match.get('date', '')
            if match_date and parser.is_current_month_match(match_date):
                filtered_matches.append(match)
            elif not match_date:
                # Include matches without date (might be live)
                filtered_matches.append(match)
        
        # Sort by priority (international matches first)
        sorted_matches = parser.sort_matches_by_priority(filtered_matches)
        
        logger.info(f"Filtered {len(matches)} matches to {len(sorted_matches)} relevant matches")
        return sorted_matches
    
    async def get_all_matches(self) -> List[Dict]:
        """Get all matches using currentMatches API only"""
        return await self.get_matches_list()
    
    async def get_match_scorecard(self, match_id: str) -> Dict:
        """Get detailed match scorecard"""
        response = await self._make_request("match_scorecard", {"id": match_id})
        return response.get("data", {})
    
    def _is_international_team(self, team_name: str) -> bool:
        """Check if team is an international team"""
        if not team_name:
            return False
            
        # Direct match
        if team_name in INTERNATIONAL_TEAMS:
            return True
            
        # Partial match for team variations
        team_lower = team_name.lower()
        for int_team in INTERNATIONAL_TEAMS:
            if int_team.lower() in team_lower or team_lower in int_team.lower():
                return True
                
        return False
    
    async def close(self):
        """Close the session"""
        if self.session:
            await self.session.close()
