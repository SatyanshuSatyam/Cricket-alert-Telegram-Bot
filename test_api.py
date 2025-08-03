#!/usr/bin/env python3
"""
Test Cricket API Connection - Current Matches Only
"""

import asyncio
import aiohttp
import json

async def test_cricket_api():
    """Test the Cricket API endpoint"""
    api_key = "48705b56-d731-44f3-8e2a-ec0fbc1a5290"
    base_url = "https://api.cricapi.com/v1"
    
    # Only test currentMatches endpoint now
    endpoint = "currentMatches"
    
    print("🏏 Testing Cricket API Connection")
    print("=" * 40)
    print(f"API Key: {api_key}")
    print(f"Base URL: {base_url}")
    print(f"Endpoint: {endpoint}")
    print()
    
    async with aiohttp.ClientSession() as session:
        print(f"🔍 Testing endpoint: {endpoint}")
        
        url = f"{base_url}/{endpoint}"
        params = {"apikey": api_key, "offset": 0}
        
        try:
            async with session.get(url, params=params, timeout=30) as response:
                print(f"   Status Code: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    
                    # Print detailed info about the response
                    if isinstance(data, dict):
                        if 'data' in data:
                            matches = data['data']
                            print(f"   ✅ Success: Found {len(matches)} current matches")
                            
                            # Show match details
                            if matches and len(matches) > 0:
                                print(f"\n📊 Sample Matches:")
                                for i, match in enumerate(matches[:3]):  # Show first 3 matches
                                    match_name = match.get('name', 'Unknown')
                                    match_status = match.get('status', 'Unknown')
                                    match_date = match.get('date', 'Unknown')
                                    teams = match.get('teamInfo', [])
                                    
                                    print(f"   {i+1}. {match_name}")
                                    print(f"      Status: {match_status}")
                                    print(f"      Date: {match_date}")
                                    
                                    if teams and len(teams) >= 2:
                                        team1 = teams[0].get('name', 'Team 1')
                                        team2 = teams[1].get('name', 'Team 2')
                                        print(f"      Teams: {team1} vs {team2}")
                                    print()
                            else:
                                print("   📭 No matches found in response")
                        else:
                            print(f"   ✅ Success: {data}")
                    else:
                        print(f"   ✅ Success: Response received")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Error: {error_text}")
                    
        except asyncio.TimeoutError:
            print(f"   ⏰ Timeout: Request took too long")
        except Exception as e:
            print(f"   ❌ Exception: {str(e)}")
    
    print("\n🎯 API Test Complete!")
    print("\nThe bot now uses ONLY the 'currentMatches' API endpoint.")
    print("This provides both live matches and upcoming matches in one call.")

if __name__ == "__main__":
    asyncio.run(test_cricket_api())
