<?php
declare(strict_types=1);
/* Optional PHP publisher for HTTPS hosting. GitHub Pages cannot execute PHP.
   No credentials are stored in this public repository. */
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, private');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');
function done(int $status,array $data): void { http_response_code($status);echo json_encode($data,JSON_UNESCAPED_UNICODE|JSON_HEX_TAG|JSON_INVALID_UTF8_SUBSTITUTE);exit; }
function fail(int $status,string $message): void { done($status,['ok'=>false,'message'=>$message]); }
$configPath=getenv('GARDEN_CMS_CONFIG')?:dirname(__DIR__,2).'/garden-cms-config.php';
$root=realpath(dirname(__DIR__));
$configReal=realpath($configPath);
if(!$configReal || !$root || strpos($configReal,$root.DIRECTORY_SEPARATOR)===0)fail(503,'Публикация на сервер пока не настроена.');
$config=require $configReal;
if(!is_array($config)||empty($config['password_hash'])||empty($config['private_dir']))fail(503,'Публикация на сервер пока не настроена.');
$private=realpath((string)$config['private_dir']);
if(!$private||!is_dir($private)||strpos($private,$root.DIRECTORY_SEPARATOR)===0||$private===$root)fail(503,'Недоступно защищённое хранилище.');
if(($_SERVER['HTTPS']??'')!=='on'&&($_SERVER['HTTPS']??'')!=='1')fail(403,'Для редактора требуется HTTPS.');
ini_set('session.use_strict_mode','1');
ini_set('session.use_only_cookies','1');
session_name('GardenEditor');
session_set_cookie_params(['lifetime'=>0,'path'=>'/','secure'=>true,'httponly'=>true,'samesite'=>'Strict']);
session_start();
$origin=$_SERVER['HTTP_ORIGIN']??'';
if($origin!==''&&$origin!=='https://'.($_SERVER['HTTP_HOST']??''))fail(403,'Недопустимый источник запроса.');
if(!isset($_SESSION['csrf']))$_SESSION['csrf']=bin2hex(random_bytes(32));
if(isset($_SESSION['last'])&&time()-(int)$_SESSION['last']>1800)unset($_SESSION['auth'],$_SESSION['last']);
$target=$root.'/shop-content.js';
$revision=is_file($target)?hash_file('sha256',$target):null;
$auth=!empty($_SESSION['auth']);
if(($_SERVER['REQUEST_METHOD']??'GET')==='GET'){
 if($auth)$_SESSION['last']=time();
 done(200,['ok'=>true,'authenticated'=>$auth,'csrf'=>$_SESSION['csrf'],'revision'=>$auth?$revision:null]);
}
if(($_SERVER['REQUEST_METHOD']??'')!=='POST')fail(405,'Метод не поддерживается.');
if(stripos($_SERVER['CONTENT_TYPE']??'','application/json')!==0)fail(415,'Ожидается JSON.');
if((int)($_SERVER['CONTENT_LENGTH']??0)>12*1024*1024)fail(413,'Файл слишком большой.');
$raw=file_get_contents('php://input',false,null,0,12*1024*1024+1);
if($raw===false||strlen($raw)>12*1024*1024)fail(413,'Файл слишком большой.');
$body=json_decode($raw,true,32);
if(!is_array($body)||!isset($body['csrf'])||!is_string($body['csrf'])||!hash_equals($_SESSION['csrf'],$body['csrf']))fail(403,'Сессия устарела. Обновите редактор.');
$action=$body['action']??'';
if($action==='login'){
 // Per-IP throttle persisted outside document root, with process-safe locking.
 $ip=hash('sha256',($_SERVER['REMOTE_ADDR']??'unknown').'|'.$config['password_hash']);
 $lock=fopen($private.'/login-'.$ip.'.json','c+');
 if(!$lock||!flock($lock,LOCK_EX))fail(503,'Вход временно недоступен.');
 $state=json_decode(stream_get_contents($lock)?:'{}',true);
 $attempts=(int)($state['attempts']??0);$until=(int)($state['until']??0);
 if($until>time()&&$attempts>=6){flock($lock,LOCK_UN);fclose($lock);fail(429,'Слишком много попыток. Повторите через 15 минут.');}
 if($until<=time()){$attempts=0;$until=time()+900;}
 $password=$body['password']??'';
 $ok=is_string($password)&&strlen($password)<=1024&&password_verify($password,(string)$config['password_hash']);
 ftruncate($lock,0);rewind($lock);fwrite($lock,json_encode(['attempts'=>$ok?0:$attempts+1,'until'=>$until]));fflush($lock);flock($lock,LOCK_UN);fclose($lock);
 if(!$ok){usleep(350000);fail(401,'Неверный пароль.');}
 session_regenerate_id(true);$_SESSION['auth']=true;$_SESSION['last']=time();$_SESSION['csrf']=bin2hex(random_bytes(32));
 done(200,['ok'=>true,'authenticated'=>true,'csrf'=>$_SESSION['csrf'],'revision'=>$revision]);
}
if(!$auth)fail(401,'Войдите в редактор.');
$_SESSION['last']=time();
if($action==='logout'){$_SESSION=[];session_destroy();done(200,['ok'=>true]);}
if($action!=='publish')fail(400,'Неизвестное действие.');
function checkImage($image): bool {
 if($image===null||$image==='')return true;
 if(is_int($image))return $image>=1&&$image<=72;
 if(!is_string($image)||strlen($image)>4000000)return false;
 if(preg_match('~^assets/[a-zA-Z0-9_./-]+$~D',$image)&&strpos($image,'..')===false)return true;
 if(preg_match('~^https?://[^\s<>]+$~iD',$image))return true;
 if(preg_match('~^data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)$~D',$image,$m)){
  $bytes=base64_decode($m[2],true);if($bytes===false)return false;
  $info=@getimagesizefromstring($bytes);return is_array($info)&&in_array($info['mime']??'', ['image/jpeg','image/png','image/webp'],true)&&$info[0]<=6000&&$info[1]<=6000;
 }
 return false;
}
$content=$body['content']??null;
if(!is_array($content))fail(422,'Некорректный каталожный файл.');
$allowed=['supplies','offers','articles','projects'];$clean=[];
foreach($allowed as $type){
 $items=$content[$type]??null;
 if(!is_array($items)||count($items)>500)fail(422,'Некорректный раздел: '.$type);
 $ids=[];$clean[$type]=[];
 foreach($items as $row){
  if(!is_array($row)||!is_string($row['id']??null)||!preg_match('~^[a-zA-Z0-9_-]{1,100}$~D',$row['id'])||isset($ids[$row['id']])||!is_string($row['title']??null)||trim($row['title'])==='')fail(422,'Запись без уникального ID или названия.');
  $ids[$row['id']]=true;$r=['id'=>$row['id']];
  foreach(['title'=>600,'summary'=>5000,'body'=>100000,'category'=>300,'price'=>300,'until'=>20,'source'=>2048,'sourceLabel'=>300] as $field=>$limit){
   if(!isset($row[$field]))continue;if(!is_string($row[$field])||strlen($row[$field])>$limit)fail(422,'Недопустимое поле '.$field);
   $r[$field]=$row[$field];
  }
  if(isset($r['source'])&&$r['source']!==''&&!preg_match('~^https?://[^\s<>]+$~iD',$r['source']))fail(422,'Некорректный источник.');
  if(!checkImage($row['image']??null))fail(422,'Недопустимое изображение.');
  $r['image']=$row['image']??'';
  if(isset($row['gallery'])){
   if(!is_array($row['gallery'])||count($row['gallery'])>40)fail(422,'Некорректная галерея.');
   foreach($row['gallery'] as $image)if(!checkImage($image))fail(422,'Недопустимое фото галереи.');
   $r['gallery']=array_values($row['gallery']);
  }
  $clean[$type][]=$r;
 }
}
$json=json_encode($clean,JSON_PRETTY_PRINT|JSON_UNESCAPED_UNICODE|JSON_HEX_TAG|JSON_HEX_AMP|JSON_HEX_APOS|JSON_HEX_QUOT|JSON_INVALID_UTF8_SUBSTITUTE);
if($json===false)fail(422,'Не удалось сериализовать содержимое.');
$lock=fopen($private.'/publish.lock','c+');if(!$lock||!flock($lock,LOCK_EX))fail(503,'Редактор занят.');
$curr=is_file($target)?hash_file('sha256',$target):null;
if(!isset($body['revision'])||!is_string($body['revision'])||$curr===null||!hash_equals($curr,$body['revision'])){flock($lock,LOCK_UN);fclose($lock);fail(409,'Опубликованная версия изменилась. Обновите страницу и проверьте черновик.');}
$temp=tempnam($root,'.shop-');
if($temp===false)fail(503,'Нет доступа на запись в каталог сайта.');
$backup=$private.'/shop-content-'.gmdate('Ymd-His').'-'.bin2hex(random_bytes(3)).'.js';
if(!copy($target,$backup)){@unlink($temp);fail(503,'Не удалось создать резервную копию.');}
@chmod($backup,0600);
if(file_put_contents($temp,'const shopContent = '.$json.";\n",LOCK_EX)===false||!chmod($temp,0644)||!rename($temp,$target)){@unlink($temp);fail(503,'Не удалось опубликовать содержимое.');}
$newRevision=hash_file('sha256',$target);
$backups=glob($private.'/shop-content-*.js')?:[];rsort($backups);foreach(array_slice($backups,10) as $b)@unlink($b);
flock($lock,LOCK_UN);fclose($lock);
done(200,['ok'=>true,'revision'=>$newRevision,'message'=>'Контент опубликован.']);
